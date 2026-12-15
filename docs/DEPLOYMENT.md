# Deployment and upgrades

[Русский](DEPLOYMENT-ru.md)

These instructions cover the changes that followed the 12 November 2026 audit. Test connectivity to your external PostgreSQL database, proxy behaviour and phone access in the actual deployment.

## Deployment model

Maintain one primary deployment process and keep persistent data outside the application image. The web process runs Gunicorn. Run migrations as a separate release step. `collectstatic` collects the public interface assets. The application stores user photos separately and serves them only after checking access.

SQLite on a persistent disk works for personal use if it can handle the workload. For multiple processes or teams, prefer PostgreSQL and test migrations, connections and backups. After switching to PostgreSQL, verify access permissions and backups independently.

## Required production configuration

Start with `.env.example`. Keep the completed file out of Git.

| Variable | Purpose |
|---|---|
| `DEBUG` | Set to `False` in production. Use `True` only for local development |
| `SECRET_KEY` | A long random secret from the environment's secure settings |
| `PUBLIC_BASE_URL` | The canonical HTTPS origin encoded in printed QR labels |
| `ALLOWED_HOSTS` | Comma-separated exact hostnames, including the host from `PUBLIC_BASE_URL`. Omit schemes, ports and wildcards |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated trusted HTTPS origins. Omit paths, trailing slashes, query parameters and credentials |
| `MEDIA_ROOT` | A persistent private directory for photos and files |
| `SQLITE_PATH` | Path to the persistent SQLite file when `DATABASE_URL` is unset |
| `DATABASE_URL` | PostgreSQL connection URL if using PostgreSQL. Keep it secret |
| `DB_SSLMODE` | PostgreSQL TLS verification. Production defaults to `verify-full`. Only choose `disable` deliberately on a protected network |
| `TRUST_PROXY_HTTPS` | Enable only when a single trusted TLS proxy is the sole route to the application |

django-axes tracks failed sign-in attempts in the database to limit retries. The current policy uses the username and the IP address of the socket peer. By default, the application ignores forwarded IP headers. Clients behind a shared proxy appear under the same proxy address, so configure additional rate limiting at the network edge. A trusted operator can reset lockouts with `python manage.py axes_reset`.

Check the current `.env.example` and `config/settings.py` for additional settings and supported value formats. Avoid legacy settings that use `*.railway.app`, a publicly known fallback `SECRET_KEY` or silenced security checks.

With `DEBUG=False`, provide a random `SECRET_KEY` of at least 50 characters and a `PUBLIC_BASE_URL`. If you omit `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`, Django takes the hostname and origin from `PUBLIC_BASE_URL`. If you copy `.env.example`, replace the local values for all three address settings. For example, with `https://inventory.example.org:8443`, set `ALLOWED_HOSTS` to `inventory.example.org` and keep the scheme and port in `CSRF_TRUSTED_ORIGINS`. Verify these values before upgrading. An incompatible configuration prevents startup.

## HTTPS and reverse proxies

Terminate TLS at a trusted proxy or on the hosting platform. When forwarding headers, ensure that external clients cannot forge them or bypass the proxy. Configure the trust boundary before accepting `X-Forwarded-Proto` or `X-Forwarded-For`.

Check the HTTP to HTTPS redirect, secure cookies, CSRF protection at sign-in, allowed hosts and form submission after sign-in. Verify HTTPS before relying on `SECURE_HSTS_*`. For internal health and readiness checks, use the application's health endpoint and the platform's probe settings.

Do not add a public `location /media/ { alias ...; }` block to Nginx. It bypasses the workspace access check for each file. Use WhiteNoise for public static assets only. Keep user media private.

## Local testing with Docker Compose

`compose.yaml` uses SQLite and a persistent volume at `/data`. This setup is for local testing. A public site requires separate HTTPS configuration. Prepare `.env` and then run these commands.

```bash
docker compose build
docker compose run --rm web python manage.py migrate --noinput
docker compose run --rm web python manage.py createsuperuser
docker compose up -d
```

Keep the volume during routine upgrades. The application runs as an unprivileged user, so check the permissions on the mounted directory. On Railway, check the platform logs to confirm that the separate migration command ran against the intended database. With SQLite, that command needs access to the same persistent disk as the web process. Photos still need persistent storage when you use an external PostgreSQL database.

Docker uses Python 3.15. The local example and the main CI matrix use Python 3.14. Docker's built-in health check requests `/health/` on the local port specified by `PORT` (default 8000), with the Host header derived from `PUBLIC_BASE_URL`. The endpoint checks whether the database responds to `SELECT 1`. Check migrations and file writes separately.

## First deployment

1. Configure persistent storage for the database and `MEDIA_ROOT`, HTTPS and secrets.
2. Install the pinned dependencies under Python 3.14 with hash verification.
3. Run the release commands from the application directory.

```bash
python manage.py check --deploy
python manage.py migrate --noinput
python manage.py collectstatic --noinput
```

4. Create an administrator with `python manage.py createsuperuser`.
5. Start Gunicorn with the command in the deployment configuration.
6. Create a separate regular account for each member. Reserve staff and superuser privileges for administrative work.
7. Check sign-in, workspace creation, photo access with `DEBUG=False`, opening a label on another device, isolation of a second workspace and the backup.

Avoid predictable passwords and shared accounts. The application currently has no public sign-up.

## Upgrading an existing installation safely

Test the upgrade on a copy before running `migrate` on the live installation with the new version.

1. Record the current application and Python versions, configuration and dependencies.
2. Schedule a maintenance window and stop writes. Back up SQLite or PostgreSQL and the corresponding media files together so the copies are consistent. Store a copy of the configuration in a secure location outside the public repository.
3. Restore the backup to a separate directory or test environment. Run migrations and checks there.
4. Verify that existing items, relationships and files are intact and that data remains private.
5. Only then upgrade the live installation. Run the release migrations, collect static assets and restart the web processes.
6. Test the main workflow with a regular account and an account from another workspace. Keep the verified backup until the monitoring period ends.

The migration moves existing items, categories and locations into a private workspace named “Импортированные данные” (“Imported data”). The first user in the database receives no automatic ownership. A superuser should review the contents and explicitly assign an existing user as owner.

```bash
python manage.py assign_workspace_owner WORKSPACE_ID USERNAME
```

Only a trusted operator with access to the application environment should run management commands. Shell and database access already confer administrative privileges.

Reverting to older code after a schema migration may be unsafe. For recovery, pair the previous code and configuration with the corresponding verified backup. Never reset a live database with Git commands.

## Backing up SQLite and media

The following command creates a new backup and refuses to overwrite an existing file.

```bash
python manage.py backup_inventory --output /secure/backups/homeinventory-2026-11-12.zip
```

The archive contains confidential data. Store it outside the checkout and public directories, restrict access and transfer it over a secure channel. Operators are responsible for encrypting disks and external backup storage and for defining a retention policy. Treat the ZIP itself as unencrypted.

A consistent SQLite snapshot covers only the database. Concurrent media changes can leave the files out of sync with it. For a full backup, pause writes or stop the web processes, or take a consistent storage snapshot that covers both. Test restoration to confirm that the backup is usable.

For PostgreSQL, use a supported version of `pg_dump` or a managed backup service and coordinate the snapshot with the media backup. The SQLite command covers SQLite installations only. Check `pg_dump` compatibility, encryption and the availability of external backup storage.

## Testing a restore

Stop the application. Restore the archive to **new paths** for the database file and the media directory. Neither path may already exist.

```bash
python manage.py restore_inventory \
  --archive /secure/backups/homeinventory-2026-11-12.zip \
  --database /srv/restore-check/db.sqlite3 \
  --media-root /srv/restore-check/media
```

The command verifies checksums, paths and SQLite integrity. The default limit is 10 GiB of uncompressed data in total. For a larger trusted backup, first check that there is enough free space for both temporary and restored files, then set the limit in bytes with `--max-bytes`. The media directory should contain regular files without symbolic links. After the restore, start a separate environment using the restored paths. Verify object counts, relationships, photos and user access before changing the production paths.

Operators use a full installation backup for recovery. Users can transfer a workspace through a portable archive. This transfer must keep other users' data and permissions private.

## Transferring a workspace through the interface

A portable ZIP contains the catalogue, including categories, locations, containers, items, prices, dates, descriptions and photos. The independent copy excludes users, roles, active loans and the activity log. For an exact restoration, use a **full backup of the database and media**.

Workspace owners and superusers can export a ZIP. The default limits are 25 MiB for the ZIP, 100 MiB after decompression, 2,000 files including `manifest.json` and 10,000 records per section. Account for the entire form when setting the proxy's request size limit.

Confirm the import in the same session within 10 minutes of the preview. The first confirmation creates a new private workspace with a single owner. If the same user uploads the same file again and still owns the imported workspace, the application reopens it and keeps any changes. Add members manually.

Before enabling imports into existing workspaces to merge data, define how to resolve conflicts. Test limits, file validity and repeated imports. The owner must explicitly decide whether to publish imported items. Copying a workspace generates new label IDs, so print fresh labels for the copy. A full installation restore preserves the original IDs.

## Checks after each release

- Anonymous requests cannot retrieve private data, CSV exports or media.
- Viewers cannot change or delete records. Direct URLs and substituted IDs cannot grant access to another workspace.
- Photos and QR codes work with `DEBUG=False`, after a restart and after redeployment.
- QR codes contain the correct HTTPS origin, and an existing printed label still works.
- Cyrillic search, filters and pagination work on the selected database.
- Each item can have only one active loan. Recording the same return twice is safe.
- Withdrawing a public listing closes access to it and keeps private fields hidden.
- A fresh backup has been created and restored. Retention and access match the owner's expectations.

Local tests alone cannot confirm behaviour on a phone, with an external database or printer, or in a specific cloud deployment. Record those results separately.
