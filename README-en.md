# HomeInventory

HomeInventory helps households, workshops and small groups keep track of possessions, storage locations and loans.

Each private workspace has members, storage locations, containers and items. Owners can share a separate public link that shows only the title and description they enter for it. They can revoke publication at any time. QR labels still require sign-in and workspace access.

The application includes item forms, photos, search, QR labels, movement history, loans and catalogue import and export. It is not an accounting system or an insurance valuation service. AI, complete offline synchronisation and automated notifications remain conditional roadmap items.

## Video guide · Your first catalog

[![Download the HomeInventory tutorial with English and Russian narration, 6 minutes 38 seconds](docs/tutorial/cover.jpg)](docs/tutorial/homeinventory.mp4?raw=true)

[**Download MP4**](docs/tutorial/homeinventory.mp4?raw=true) · [Chapters and transcripts](docs/tutorial/README.md) · [Download the browser player](docs/tutorial/player.html?raw=true)

Build a family photography kit, find a camera by QR code, record a loan and return, publish a separate listing and transfer the catalogue with photos. The recording shows the Russian interface with English step titles and a pointer highlighting each control.

English audio plays by default. In VLC, use **Audio → Audio Track** to switch to Russian. In a browser, download both files, open `player.html`, choose `homeinventory.mp4` and select **English** or **Русский**. Both languages have captions.

## Access and data transfer

Viewers can read the catalogue and download a CSV of **all items in the active workspace**, even when filters are applied. Editors can also update the catalogue and record loans and returns. Owners additionally manage membership, publication and ZIP exports. Superusers have access to all workspaces.

The first import of a ZIP creates a new private workspace with the catalogue and photos. Accounts, roles, loans, movement history and public listings stay behind. Print new labels for imported items and containers. Keep both exports private. Back up the database and media together to restore the full installation.

## Development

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

Open [http://localhost:8000](http://localhost:8000), sign in and create a workspace. There is no public signup. The administrator creates accounts and workspace owners assign roles. Use an ordinary account for everyday work.

The built-in scanner accepts links from the same origin as the open page. Use the scheme, host and port configured in `PUBLIC_BASE_URL`. The local server above is only available on this computer. For a phone camera, use an HTTPS deployment reachable from the phone and set its address before printing labels.

```bash
python manage.py test --settings=config.test_settings
python manage.py makemigrations --check --dry-run --settings=config.test_settings
```

Back up the database and media before updating. Legacy data is migrated into a private workspace initially accessible only to superusers; assigning an owner is an explicit operation. Production needs a strong secret key, exact hosts/origins, HTTPS and persistent private media storage. Never serve media directly around application authorisation.

See the [deployment guide](docs/DEPLOYMENT.md), [audit response](docs/AUDIT-RESPONSE.md), [roadmap](docs/ROADMAP.md) and [contribution guide](CONTRIBUTING.md). The detailed operational documentation is currently in Russian.

No project licence has been chosen by the owner yet. The previous MIT badge did not grant an MIT licence. Third-party components retain their own licences.
