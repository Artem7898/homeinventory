"""Bounded, portable workspace archives; never extracts paths supplied by a client."""

import hashlib
import io
import json
import re
import stat
import uuid
import zipfile
import zlib

from django import forms
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import IntegrityError, transaction
from django.template.defaultfilters import filesizeformat
from django.utils.translation import gettext as _

MAX_RECORDS = 10000
PHOTO_NAME = re.compile(r"photos/[0-9a-f-]{36}\.(?:jpg|png)\Z")


def check_archive_size(size):
    if size > settings.ARCHIVE_MAX_BYTES:
        raise ValidationError(
            _("The archive exceeds %(maximum)s.") % {"maximum": filesizeformat(settings.ARCHIVE_MAX_BYTES)}
        )


def _rows(manifest, key):
    rows = manifest.get(key)
    if not isinstance(rows, list) or len(rows) > MAX_RECORDS:
        raise ValidationError(_("Invalid archive section “%(section)s”.") % {"section": key})
    seen = set()
    for row in rows:
        if (
            not isinstance(row, dict)
            or not isinstance(row.get("id"), str)
            or not row["id"].strip()
            or row["id"] in seen
        ):
            raise ValidationError(_("Duplicate or invalid ID in “%(section)s”.") % {"section": key})
        seen.add(row["id"])
        if (
            not isinstance(row.get("name"), str)
            or not row["name"].strip()
            or len(row["name"]) > (200 if key in {"items", "containers"} else 100)
        ):
            raise ValidationError(_("Check the record names in the archive."))
        if not isinstance(row.get("description", ""), str) or len(row.get("description", "")) > 100000:
            raise ValidationError(_("Invalid description."))
    return rows


def inspect_archive(data):
    """Validate all metadata, references and bytes before opening a transaction."""
    from locations.models import Location

    check_archive_size(len(data))
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
        infos = zf.infolist()
        if len(infos) > settings.ARCHIVE_MAX_FILES or len({x.filename for x in infos}) != len(infos):
            raise ValidationError(_("The archive contains too many files or duplicate filenames."))
        if sum(x.file_size for x in infos) > settings.ARCHIVE_MAX_EXPANDED_BYTES:
            maximum = filesizeformat(settings.ARCHIVE_MAX_EXPANDED_BYTES)
            raise ValidationError(_("The uncompressed archive exceeds %(maximum)s.") % {"maximum": maximum})
        for info in infos:
            if info.flag_bits & 1 or stat.S_ISLNK(info.external_attr >> 16):
                raise ValidationError(_("Encrypted files and links are not allowed."))
            if info.filename != "manifest.json" and not PHOTO_NAME.fullmatch(info.filename):
                raise ValidationError(_("Invalid path in the archive."))
            if (
                info.file_size > settings.ARCHIVE_MAX_BYTES
                or info.file_size > max(1, info.compress_size) * 200
            ):
                raise ValidationError(_("Invalid compression ratio."))
        manifest_info = zf.getinfo("manifest.json")
        if manifest_info.file_size > 8 * 1024 * 1024:
            raise ValidationError(_("The archive manifest is too large."))
        manifest = json.loads(zf.read("manifest.json"))
        if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
            raise ValidationError(_("Unsupported archive version."))
        space = manifest.get("workspace", {})
        if (
            not isinstance(space, dict)
            or not isinstance(space.get("name"), str)
            or not space["name"].strip()
            or len(space["name"]) > 160
        ):
            raise ValidationError(_("The workspace name is missing or invalid."))
        if space.get("kind") not in {"home", "workshop", "community"}:
            raise ValidationError(_("Unknown workspace type."))
        rows = {key: _rows(manifest, key) for key in ("categories", "locations", "containers", "items")}
        ids = {key: {r["id"] for r in value} for key, value in rows.items()}
        for row in rows["categories"]:
            if not isinstance(row.get("icon", ""), str) or len(row.get("icon", "")) > 50:
                raise ValidationError(_("Invalid category icon."))
        price_field = forms.DecimalField(max_digits=10, decimal_places=2, min_value=0, required=False)
        date_field = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
        for row in rows["items"]:
            if row.get("price") is not None and not isinstance(row["price"], str):
                raise ValidationError(_("Invalid price format."))
            price = price_field.clean(row.get("price"))
            row["price"] = str(price) if price is not None else None
            value = row.get("purchase_date")
            if value is not None and not isinstance(value, str):
                raise ValidationError(_("Invalid purchase date."))
            date = date_field.clean(value)
            row["purchase_date"] = date.isoformat() if date is not None else None
        refs = {
            "locations": {"parent": "locations"},
            "containers": {"location": "locations"},
            "items": {"category": "categories", "location": "locations", "container": "containers"},
        }
        for key, fields in refs.items():
            for row in rows[key]:
                for field, target in fields.items():
                    ref = row.get(field)
                    if ref is not None and (not isinstance(ref, str) or ref not in ids[target]):
                        raise ValidationError(_("The archive refers to a missing record."))
                if key == "items" and row.get("location") and row.get("container"):
                    raise ValidationError(_("An item cannot be assigned to both a container and a location."))
        parents = {r["id"]: r.get("parent") for r in rows["locations"]}
        for node in parents:
            chain = set()
            while node is not None:
                if node in chain or len(chain) >= Location.MAX_DEPTH:
                    raise ValidationError(_("The location hierarchy contains a cycle or is too deep."))
                chain.add(node)
                node = parents[node]
        files = {}
        used = set()
        for row in rows["items"]:
            photo = row.get("photo")
            if photo is None:
                continue
            if (
                not isinstance(photo, dict)
                or not isinstance(photo.get("path"), str)
                or not PHOTO_NAME.fullmatch(photo["path"])
            ):
                raise ValidationError(_("Invalid photo metadata."))
            if photo["path"] in used:
                raise ValidationError(_("Duplicate photo in the archive."))
            used.add(photo["path"])
            content = zf.read(photo["path"])
            if hashlib.sha256(content).hexdigest() != photo.get("sha256"):
                raise ValidationError(_("The photo checksum does not match."))
            # The same upload validation/re-encoding contract as ordinary forms.
            from inventory.forms import clean_photo

            files[row["id"]] = clean_photo(ContentFile(content, name=photo["path"].split("/")[-1]))
        if used != {x.filename for x in infos if x.filename != "manifest.json"}:
            raise ValidationError(_("The archive contains files missing from its manifest."))
        return manifest, files
    except ValidationError:
        raise
    except (
        zipfile.BadZipFile,
        zlib.error,
        KeyError,
        ValueError,
        TypeError,
        OSError,
        RuntimeError,
        RecursionError,
    ) as exc:
        raise ValidationError(_("The archive is damaged or unsupported.")) from exc


def export_workspace(workspace):
    from categories.models import Category
    from inventory.models import Container, Item
    from locations.models import Location

    data = {"schema_version": 1, "workspace": {"name": workspace.name, "kind": workspace.kind}}

    def ref(value):
        return str(value) if value is not None else None

    data["categories"] = [
        {"id": str(x.pk), "name": x.name, "icon": x.icon}
        for x in Category.objects.filter(workspace=workspace).order_by("pk")
    ]
    data["locations"] = [
        {"id": str(x.pk), "name": x.name, "description": x.description, "parent": ref(x.parent_id)}
        for x in Location.objects.filter(workspace=workspace).order_by("pk")
    ]
    data["containers"] = [
        {
            "id": str(x.pk),
            "name": x.name,
            "description": x.description,
            "location": ref(x.location_id),
            "label_id": str(x.label_id),
        }
        for x in Container.objects.filter(workspace=workspace).order_by("pk")
    ]
    data["items"] = []
    target = io.BytesIO()
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        total = 0
        for item in Item.objects.filter(workspace=workspace).order_by("pk").iterator(chunk_size=200):
            row = {
                "id": str(item.pk),
                "name": item.name,
                "description": item.description,
                "category": ref(item.category_id),
                "location": ref(item.location_id),
                "container": ref(item.container_id),
                "price": str(item.price) if item.price is not None else None,
                "purchase_date": item.purchase_date.isoformat() if item.purchase_date else None,
                "label_id": str(item.label_id),
                "photo": None,
            }
            if item.photo:
                with item.photo.open("rb") as f:
                    content = f.read(settings.ARCHIVE_MAX_BYTES + 1)
                total += len(content)
                if total > settings.ARCHIVE_MAX_BYTES:
                    raise ValidationError(
                        _("The photos exceed the %(maximum)s catalog archive limit. Use a server backup.")
                        % {"maximum": filesizeformat(settings.ARCHIVE_MAX_BYTES)}
                    )
                # Export refuses stale/missing/unvalidated image paths instead of silently dropping data.
                from inventory.forms import clean_photo

                normalized = clean_photo(ContentFile(content, name=item.photo.name))
                content = normalized.read()
                suffix = ".png" if normalized.name.lower().endswith(".png") else ".jpg"
                path = f"photos/{uuid.uuid4()}{suffix}"
                zf.writestr(path, content)
                row["photo"] = {"path": path, "sha256": hashlib.sha256(content).hexdigest()}
            data["items"].append(row)
            if len(data["items"]) > MAX_RECORDS:
                raise ValidationError(_("Too many records for a catalog archive."))
        zf.writestr("manifest.json", json.dumps(data, ensure_ascii=False))
    result = target.getvalue()
    inspect_archive(result)
    return result


def import_workspace(data, *, user):
    """Import into a new private space; never trusts exported user IDs or permissions."""
    from categories.models import Category
    from inventory.models import Container, Item
    from locations.models import Location
    from workspaces.models import Membership, Workspace

    manifest, files = inspect_archive(data)
    key = hashlib.sha256(str(user.pk).encode() + b":" + hashlib.sha256(data).digest()).hexdigest()
    existing = Workspace.objects.filter(import_key=key).first()
    if existing:
        if not Membership.objects.filter(workspace=existing, user=user, role="owner").exists():
            raise ValidationError(_("The previously imported archive is no longer available."))
        return existing, False
    saved_files = []
    try:
        with transaction.atomic():
            space = Workspace.objects.create(
                name=manifest["workspace"]["name"], kind=manifest["workspace"]["kind"], import_key=key
            )
            Membership.objects.create(workspace=space, user=user, role="owner")
            maps = {key: {} for key in ("categories", "locations", "containers", "items")}
            for row in manifest["categories"]:
                obj = Category(workspace=space, name=row["name"], icon=row.get("icon", ""))
                obj.full_clean()
                obj.save()
                maps["categories"][row["id"]] = obj
            for row in manifest["locations"]:
                obj = Location.objects.create(
                    workspace=space, name=row["name"], description=row.get("description", "")
                )
                maps["locations"][row["id"]] = obj
            for row in manifest["locations"]:
                obj = maps["locations"][row["id"]]
                obj.parent = maps["locations"].get(row.get("parent"))
                obj.full_clean()
                obj.save()
            for row in manifest["containers"]:
                obj = Container(
                    workspace=space,
                    name=row["name"],
                    description=row.get("description", ""),
                    location=maps["locations"].get(row.get("location")),
                )
                obj.full_clean()
                obj.save()
                maps["containers"][row["id"]] = obj
            for row in manifest["items"]:
                obj = Item(
                    workspace=space,
                    name=row["name"],
                    description=row.get("description", ""),
                    category=maps["categories"].get(row.get("category")),
                    location=maps["locations"].get(row.get("location")),
                    container=maps["containers"].get(row.get("container")),
                    price=row["price"],
                    purchase_date=row["purchase_date"],
                )
                if row["id"] in files:
                    obj.photo = files[row["id"]]
                obj.full_clean()
                try:
                    obj.save()
                finally:
                    if obj.photo and obj.photo._committed:
                        saved_files.append((obj.photo.storage, obj.photo.name))
        return space, True
    except Exception as exc:
        for storage, name in saved_files:
            storage.delete(name)
        if isinstance(exc, IntegrityError):
            existing = Workspace.objects.filter(
                import_key=key, memberships__user=user, memberships__role="owner"
            ).first()
            if existing:
                return existing, False
        raise
