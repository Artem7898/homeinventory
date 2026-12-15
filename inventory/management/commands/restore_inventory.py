import hashlib
import json
import os
import shutil
import sqlite3
import stat
import tempfile
import zipfile
import zlib
from contextlib import closing
from pathlib import Path, PurePosixPath

from django.core.management.base import BaseCommand, CommandError
from django.utils.translation import gettext as _

from ..backup import BACKUP_KIND, MAX_MANIFEST_BYTES, MAX_MEMBERS


class Command(BaseCommand):
    @property
    def help(self):
        return _("Verify and restore an offline backup to new paths without replacing existing data.")

    def add_arguments(self, parser):
        parser.add_argument("--archive", required=True)
        parser.add_argument("--database", required=True)
        parser.add_argument("--media-root", required=True)
        parser.add_argument("--max-bytes", type=int, default=10 * 1024**3)

    def handle(self, *args, **options):
        db = Path(options["database"]).resolve()
        media = Path(options["media_root"]).resolve()
        if db.exists() or media.exists():
            raise CommandError(
                _("Choose new database and media paths. Existing paths cannot be overwritten.")
            )
        if db.is_relative_to(media) or media.is_relative_to(db):
            raise CommandError(_("The database and media paths must not overlap."))
        created_db = created_media = False
        try:
            db.parent.mkdir(parents=True, exist_ok=True)
            media.parent.mkdir(parents=True, exist_ok=True)
            with (
                zipfile.ZipFile(options["archive"]) as zf,
                tempfile.TemporaryDirectory(dir=db.parent) as dbtemp,
                tempfile.TemporaryDirectory(dir=media.parent) as mediatemp,
            ):
                infos = zf.infolist()
                names = [x.filename for x in infos]
                if (
                    len(names) != len(set(names))
                    or len(names) > MAX_MEMBERS
                    or sum(x.file_size for x in infos) > options["max_bytes"]
                ):
                    raise CommandError(_("Invalid size or duplicate files."))
                for info in infos:
                    path = PurePosixPath(info.filename)
                    if (
                        path.is_absolute()
                        or ".." in path.parts
                        or "\\" in info.filename
                        or stat.S_ISLNK(info.external_attr >> 16)
                        or info.flag_bits & 1
                    ):
                        raise CommandError(
                            _("The backup contains an invalid path, a link or an encrypted file.")
                        )
                    if info.filename not in {"backup.json", "database.sqlite3"} and (
                        not info.filename.startswith("media/") or path.parts == ("media",)
                    ):
                        raise CommandError(_("Unknown file in the backup."))
                if zf.getinfo("backup.json").file_size > MAX_MANIFEST_BYTES:
                    raise CommandError(_("The manifest is too large."))
                manifest = json.loads(zf.read("backup.json"))
                if not isinstance(manifest, dict):
                    raise CommandError(_("The manifest must be an object."))
                if manifest.get("schema_version") != 1 or manifest.get("kind") != BACKUP_KIND:
                    raise CommandError(_("Unknown backup format."))
                files = manifest["files"]
                if not isinstance(files, dict) or any(
                    not isinstance(v, dict)
                    or not isinstance(v.get("size"), int)
                    or not isinstance(v.get("sha256"), str)
                    for v in files.values()
                ):
                    raise CommandError(_("Invalid file metadata."))
                if set(files) != set(names) - {"backup.json"} or "database.sqlite3" not in files:
                    raise CommandError(_("The files do not match the manifest."))
                staged_db = Path(dbtemp) / "database.sqlite3"
                staged_media = Path(mediatemp)
                for name, details in files.items():
                    dest = (
                        staged_db
                        if name == "database.sqlite3"
                        else staged_media.joinpath(*PurePosixPath(name).parts[1:])
                    )
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    digest = hashlib.sha256()
                    size = 0
                    with zf.open(name) as src, dest.open("xb") as output:
                        for chunk in iter(lambda: src.read(1024 * 1024), b""):
                            digest.update(chunk)
                            size += len(chunk)
                            if size > options["max_bytes"]:
                                raise CommandError(_("Size limit exceeded."))
                            output.write(chunk)
                    if size != details["size"] or digest.hexdigest() != details["sha256"]:
                        raise CommandError(_("The checksum or file size does not match."))
                with closing(sqlite3.connect(staged_db)) as connection:
                    if connection.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                        raise CommandError(_("SQLite integrity_check failed."))
                # Exclusive creation, even if a destination appeared since validation.
                fd = os.open(db, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                created_db = True
                with os.fdopen(fd, "wb") as output, staged_db.open("rb") as source:
                    shutil.copyfileobj(source, output)
                media.mkdir(mode=0o700)
                created_media = True
                for path in staged_media.iterdir():
                    shutil.move(str(path), media / path.name)
            self.stdout.write(
                self.style.SUCCESS(
                    _(
                        "Backup verified and restored to new paths. Stop the application before switching paths."
                    )
                )
            )
        except (
            OSError,
            sqlite3.Error,
            zipfile.BadZipFile,
            zlib.error,
            RuntimeError,
            KeyError,
            ValueError,
            TypeError,
            CommandError,
        ) as exc:
            if created_db:
                db.unlink(missing_ok=True)
            if created_media:
                shutil.rmtree(media)
            raise CommandError(str(exc)) from exc
