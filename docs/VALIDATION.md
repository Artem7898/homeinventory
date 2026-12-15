# Checks before pushing the branch

[Русский](VALIDATION-ru.md)

## English and Russian interface

The checks below used a disposable installation with application revision `dd00306`. They cover local runs only.

- All 110 tests passed on SQLite, PostgreSQL 17 and SQLite in Docker. The eight language tests cover the default, cookie, URL and search parameters, forms, errors, QR alt text, member roles, CSV, public listings, admin pages and the scanner catalog.
- Chromium started in Russian with an English interface on first visit. Enter and Space switched languages. Reloading preserved the selection, and the catalog retained Cyrillic search terms and item names. The catalog fit widths of 320, 390, 768, 1080 and 1440 pixels.
- The scanner decoded 156 generated PNG files in Chromium, including 21 that needed a second attempt with a slightly rotated copy. The original files stayed unchanged.
- Ruff, the migration consistency check, the production configuration check, static file collection and the Docker startup and persistence checks passed. Four migrations update model and field metadata.
- The 06:40 guide has nine chapters, English and Russian audio and two subtitle tracks. FFmpeg decoded the video and both audio tracks. Chromium switched narration and captions during playback, kept the playback position while paused and opened all nine chapters.

## 15 December 2026

The application revision tested was `090f3fdac8ec8bfd58ad19cbf9a154740adb9dd9`, based on `9612b6a`. The checks ran locally on test data. The results exclude remote GitHub Actions runs, live infrastructure and physical cameras.

| Check | Result |
|---|---|
| Dependencies | pip-audit reported published advisories for the original Django 6.1.3 and the development dependency filelock 4.2.10. Both dependency lists passed after updates to 6.1.4 and 4.6.1 respectively. Installation with hash verification and `pip check` passed. |
| Python 3.14.9 | 102 of 102 tests passed on SQLite and 102 of 102 on local PostgreSQL 17. |
| Docker, Python 3.15.2 | 102 of 102 tests passed on SQLite. Checks also covered migrations, running as a non-root user, `DEBUG=False`, port 9000 and file persistence after a restart. |
| Project checks | Ruff, `check`, `makemigrations --check --dry-run` and `check --deploy --fail-level WARNING` passed. No schema changes. |
| Static files and proxy | `collectstatic` collected 162 files. For three duplicate admin paths, `findstatic` confirmed that Unfold takes precedence over Django. The local Nginx example passed `nginx -t`. |
| Chromium | Checks covered signing in, creating a workspace, assigning a viewer, selecting a container from its detail page, purchase date, photos, search, reading a QR code from a PNG, labels, another user's access and transferring a ZIP through the preview step. |
| Backups | A restore to a separate test SQLite database matched the original data in all 24 tables and the photo contents. Checks also covered refusal to overwrite existing files and handling of an incorrect checksum. |

The checks reflect the project's aim of showing what people own, where it is and who has it. An item page shows the chain of storage locations. Renaming an item adds no movement record. An editor can close a loan after the borrower has left the workspace. The log retains the original and destination locations. For moves between containers in one room, the log omits container names.

The dependency check reflects published advisories available on the date of the run. The security review covered the project's existing application tests, Django settings and dependencies. Its scope excluded penetration testing and discovery of new vulnerabilities.

## Earlier checks during modernisation

The following checks ran on 12 November 2026 (Europe/Moscow) on the `codex/homeinventory-modernization` branch.

The checks ran locally in the cloud environment before the change was pushed. This record makes no claim about the subsequent GitHub Actions run.

| Check | Result |
|---|---|
| Project tests on SQLite, Python 3.14.9 | 83 run, 83 passed, 0 failures or errors. |
| Project tests on PostgreSQL 17 | 83 run, 83 passed, including legacy data migration. |
| Project tests in Docker, Python 3.14.10 | 83 run, 83 passed. |
| `makemigrations --check --dry-run` | Models and migrations matched. |
| Ruff | All enabled checks passed. |
| Production `check --deploy` with valid required settings | 0 issues, 0 silenced. |
| Installation of all pinned dependencies with hash verification | Passed in `.venv` and Docker. |
| pip-audit on runtime requirements | 12 packages, 0 known vulnerabilities at the time of the check. |
| Docker build and `scripts/docker_smoke.sh` | Migrations, a non-root user, the health check and persistence after restart all passed. |
| `scripts/browser_smoke.py` | Passed sign-in, creation of a workspace, location, container and item with a photo, Cyrillic search, private media, QR PNG generation, decoding a real PNG with the local scanning library, printable labels and isolation from another user. |
| Additional browser checks | 10 screens at widths of 320, 390 and 1440 px. All 30 combinations returned HTTP 200, with no horizontal overflow. On the test data, axe found no violations in the WCAG A/AA/2.1 checks. |
| QR URL validation | All 21 cases passed for permitted and invalid links. |
| Backup and restore | Unit tests covered files, SQLite, checksums and refusal to overwrite. A separate backup of the working SQLite database was restored to new paths. Row counts matched for all application tables. |
| Migration of the working database | A separate backup was created before the new schema was applied successfully. |

## Reproducing the checks

```bash
python -m pip install --require-hashes -r requirements-dev.txt
python manage.py test --settings=config.test_settings
python manage.py makemigrations --check --dry-run --settings=config.test_settings
ruff check .
pip-audit --require-hashes -r requirements.txt --progress-spinner off
pip-audit --require-hashes -r requirements-dev.txt --progress-spinner off
python -m playwright install chromium
python scripts/browser_smoke.py

docker build -t homeinventory:test .
docker run --rm homeinventory:test python manage.py test --settings=config.test_settings
sh scripts/docker_smoke.sh homeinventory:test
```

The browser script creates a temporary SQLite database, media directory, users and local server. It leaves the existing database untouched. The QR PNG check uses no external images, proxy CA bypass or camera stub. In a managed environment, downloads of images or packages may require a trusted CA. Keep TLS verification enabled.

For PostgreSQL, set `DATABASE_URL` to a dedicated local test server and use `DB_SSLMODE=disable` only for this isolated check. Run the same test command. In production, connections to external PostgreSQL verify the certificate and server name by default.

## Limits of the evidence

- The QR code was decoded from a file. Physical Android and iOS cameras, printers and real paper labels remain untested.
- A manual check with a screen reader is still needed alongside automated accessibility checks.
- The checks made no changes to Railway, the user's production PostgreSQL server, infrastructure TLS or external backup storage.
- A SQLite backup contains accounts and private files. Keep test artefacts and backups out of Git.
- Pilots, demand validation, AI/OCR, full offline use and a project licence remain separate steps in the [roadmap](ROADMAP.md).
