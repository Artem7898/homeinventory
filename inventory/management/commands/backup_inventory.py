"""Offline operational backup. Operators must stop writers before invoking it."""

import hashlib
import json
import os
import sqlite3
import stat
import tempfile
import zipfile
from contextlib import closing
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils.translation import gettext as _

from ..backup import BACKUP_KIND, MAX_MANIFEST_BYTES, MAX_MEMBERS


def _media_files(media):
    def on_error(exc):
        # A fresh catalog may have no media directory yet.
        if isinstance(exc, FileNotFoundError) and Path(exc.filename) == media:
            return
        raise exc

    # Unlike rglob(), walk lets us fail the backup on unreadable directories.
    for directory, _subdirs, filenames in media.walk(on_error=on_error):
        for filename in sorted(filenames):
            path = directory / filename
            name = "media/" + path.relative_to(media).as_posix()
            if not stat.S_ISREG(path.lstat().st_mode) or "\\" in name:
                raise CommandError(_("Unsupported file or link in media “%(name)s”.") % {"name": name})
            yield path, name


class Command(BaseCommand):
    @property
    def help(self):
        return _("Back up SQLite and media after stopping all processes that write data.")

    def add_arguments(self, parser):
        parser.add_argument("--output", required=True)

    def handle(self, *args, **options):
        db = settings.DATABASES["default"]
        if db["ENGINE"] != "django.db.backends.sqlite3" or db["NAME"] == ":memory:":
            raise CommandError(
                _(
                    "This command requires a file-based SQLite database. For PostgreSQL, run pg_dump and copy MEDIA_ROOT in maintenance mode."
                )
            )
        source = Path(db["NAME"]).resolve()
        target = Path(options["output"]).resolve()
        media = Path(settings.MEDIA_ROOT).resolve()
        if not source.is_file():
            raise CommandError(_("Database file not found."))
        if target == source or target.is_relative_to(media):
            raise CommandError(
                _("Store the archive separately from the database and outside the media directory.")
            )
        owned = False
        try:
            fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            owned = True
            with os.fdopen(fd, "wb") as output, tempfile.TemporaryDirectory() as temp:
                snapshot = Path(temp) / "database.sqlite3"
                with (
                    closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as src,
                    closing(sqlite3.connect(snapshot)) as dst,
                ):
                    src.backup(dst)
                entries = [(snapshot, "database.sqlite3")]
                for entry in _media_files(media):
                    entries.append(entry)
                    if len(entries) + 1 > MAX_MEMBERS:  # Include backup.json.
                        raise CommandError(_("Too many files to restore from a ZIP archive."))
                manifest = {"schema_version": 1, "kind": BACKUP_KIND, "files": {}}
                with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as zf:
                    for path, name in entries:
                        digest = hashlib.sha256()
                        size = 0
                        with path.open("rb") as src, zf.open(name, "w", force_zip64=True) as dest:
                            for chunk in iter(lambda: src.read(1024 * 1024), b""):
                                digest.update(chunk)
                                size += len(chunk)
                                dest.write(chunk)
                        manifest["files"][name] = {"sha256": digest.hexdigest(), "size": size}
                    metadata = json.dumps(manifest, ensure_ascii=False).encode("utf-8")
                    if len(metadata) > MAX_MANIFEST_BYTES:
                        raise CommandError(_("The file manifest is too large to restore from a ZIP archive."))
                    zf.writestr("backup.json", metadata)
            self.stdout.write(
                self.style.SUCCESS(
                    _("Backup created. Keep it private because it contains user accounts and personal files.")
                )
            )
        except (OSError, sqlite3.Error, zipfile.BadZipFile, ValueError, RuntimeError, CommandError) as exc:
            if owned:
                target.unlink(missing_ok=True)
            raise CommandError(str(exc)) from exc
