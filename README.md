# HomeInventory

HomeInventory helps households, workshops and small groups keep track of what they own, where it is and who has borrowed it.

Each private workspace has members, storage locations, containers and items. Owners can share a separate public link that shows only the title and description they enter for that listing.

[Русский](README-ru.md) · [Español](README-es.md) · [Deployment](docs/DEPLOYMENT.md) · [Roadmap](docs/ROADMAP.md) · [Audit response](docs/AUDIT-RESPONSE.md) · [Validation results](docs/VALIDATION.md)

## Video guide · Your first catalog

[![Download the HomeInventory video guide with English and Russian narration, 06:40](docs/tutorial/cover.jpg)](docs/tutorial/homeinventory.mp4?raw=true)

[**Download MP4**](docs/tutorial/homeinventory.mp4?raw=true) · [Chapters and transcript](docs/tutorial/README.md) · [Download the browser player](docs/tutorial/player.html?raw=true)

In 6 minutes and 40 seconds, build a family photography kit, find a camera by QR code, record a loan and return, publish a separate listing and transfer the catalog with photos.

The recording shows the app in English. Step 3 demonstrates switching from **English** to **Русский** and back. The video includes narration and subtitles in both languages, with English selected by default.

In VLC, use **Audio → Audio Track** to switch to Russian. To watch in a browser, download both files, open `player.html`, choose **English** or **Русский** and select `homeinventory.mp4`. Use **Captions** to show subtitles in the selected language.

## Interface language

The app opens in English by default. Select **English** or **Русский** at the top of the page, including on the sign-in screen. A browser cookie remembers your choice for one year. Submit any form you’re editing before switching. The page reloads with the same URL and search parameters. QR label links stay the same.

Language prefixes such as `/en/<path>` and `/ru/<path>` are only a proposal. If the app adopts them, existing QR links should continue to work without a prefix.

## What you can do

- Create separate workspaces for a household, workshop or community with owner, editor and viewer roles.
- Add items and photos through regular forms and organize items by location and container.
- Search and filter the catalog, print labels and scan QR codes to open records you can access.
- Move containers and items and review their movement history.
- Record a loan to a member and mark the item as returned.
- Publish a listing and withdraw it later. Regular QR labels still require sign-in and workspace access.
- Download the item list as CSV and transfer the catalog with photos in a ZIP file.

Accounting, professional stock control and insurance valuations are outside the scope of the app. AI, full offline use and automated notifications remain proposals.

## Access and data transfer

Viewers can read the catalog and download a CSV of **all items in the active workspace**, even when filters are applied. Editors can also update the catalog and record loans and returns. Owners additionally manage membership, publication and ZIP exports. Superusers have access to all workspaces.

The first import of a ZIP creates a new private workspace. Accounts, roles, loans, movement history and public listings stay behind. **Print new labels** for the imported items and containers. Keep both exports private. To restore the full installation, [back up the database and media together](docs/DEPLOYMENT.md).

## Local setup

This example uses Python 3.14. [requirements.txt](requirements.txt) pins Django and the other dependencies. SQLite is the default database. The shared requirements include `psycopg2`, so building it from source requires a C compiler, Python and PostgreSQL development headers and `pg_config` even when using SQLite.

```bash
git clone https://github.com/Artem7898/homeinventory.git
cd homeinventory
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
cp .env.example .env
```

The example environment already sets `DEBUG=True` for local development.

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
python manage.py runserver 127.0.0.1:8000
```

Open [http://localhost:8000](http://localhost:8000), sign in and create a workspace. There is no public sign-up. An administrator creates accounts, and workspace owners add existing users and assign roles. Use a regular account without admin privileges for everyday work.

The built-in scanner accepts links from the same origin as the open page. Use the scheme, host and port configured in `PUBLIC_BASE_URL`. The local server above is only available on this computer. For a phone camera, use an [HTTPS deployment](docs/DEPLOYMENT.md) reachable from the phone and set its address before printing labels.

If you use `uv`, substitute the following commands for the environment creation and dependency installation steps above. Then activate the environment and continue with `cp .env.example .env`.

```bash
uv venv --python 3.14 .venv
uv pip sync --python .venv/bin/python --require-hashes requirements.txt
```

## Upgrading an existing installation

Before running migrations, make a consistent backup of the database **and** media files. Test the restore on a separate copy. Keep the original data intact until the backup is verified. Follow the [upgrade guide](docs/DEPLOYMENT.md) for the complete procedure.

The migration moves legacy items, categories and locations into a private workspace named “Импортированные данные” (“Imported data”). Initially, only superusers can access it. Review the contents and assign an owner explicitly.

## Checks before submitting changes

```bash
python manage.py test --settings=config.test_settings
python manage.py makemigrations --check --dry-run --settings=config.test_settings
```

Check production settings separately with the required variables and `DEBUG=False`.

```bash
python manage.py check --deploy --fail-level WARNING
```

Run the tests even when `check` passes. Keep warnings visible. The CI workflow and [contribution guide](CONTRIBUTING.md) cover browser scenarios and dependency checks. Test a real camera and printed label separately from emulated QR scanning.

## Secure deployment

Production requires a dedicated `SECRET_KEY`, exact `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`, a canonical HTTPS origin in `PUBLIC_BASE_URL` and persistent private storage. Keep `.env`, the database, photos and backups out of Git. Configure your reverse proxy so access to `media/` always goes through the application's permission checks.

Run migrations in a separate release step and schedule regular backups. See the [deployment guide](docs/DEPLOYMENT.md) for details.

## Contributing and licensing

The [contribution guide](CONTRIBUTING.md) describes requirements for changes and tests. The owner has yet to choose a project license. Neither the historical MIT badge nor the public repository grants an MIT license. Third-party components retain their own licenses.
