# Contributing to HomeInventory

[Русский](CONTRIBUTING-ru.md)

HomeInventory helps people find their belongings, keep storage locations up to date and share items safely. Each feature should address a clear user need and have a verifiable outcome.

## Making changes

Use a separate branch and keep changes small and focused. A cloud task already has an isolated checkout. Create another Git worktree only when needed or requested. Keep `.env`, databases, media, backups, virtual environments, tokens and personal data out of commits.

Describe the problem, the new behaviour, the commands you ran and any remaining limitations. A planned feature or a test run that discovered zero tests provides no evidence that the feature works.

## Setup

Follow [README.md](README.md). For development, run `python -m pip install --require-hashes -r requirements-dev.txt`. To change runtime dependencies, edit `requirements.in` and regenerate both lock files using the commands in their headers. Keep TLS, signature and hash verification enabled.

Back up your data before making schema changes. Migrations must preserve existing items and files and must never grant access to an arbitrary user.

## Translations

The project uses Django internationalisation (i18n) with English source strings. Mark text for translation with `gettext` or `gettext_lazy` in Python and `{% translate %}` or `{% blocktranslate %}` in templates. Install GNU gettext and run the following from the project root to extract messages.

```bash
python manage.py makemessages -l ru --ignore=.venv --ignore=venv --ignore=staticfiles --ignore='*/migrations/*' --ignore='docs/*' --no-wrap --settings=config.test_settings
python manage.py makemessages -d djangojs --ignore=inventory/static/vendor -l ru --ignore=.venv --ignore=venv --ignore=staticfiles --ignore='*/migrations/*' --ignore='docs/*' --no-wrap --settings=config.test_settings
```

Review the Russian translations in `locale/ru/LC_MESSAGES/django.po` and the scanner’s JavaScript messages in `djangojs.po`, including any entries marked `fuzzy`. Preserve placeholders and plural forms. Compile both catalogues after editing.

```bash
python manage.py compilemessages -l ru --ignore=.venv --ignore=venv --ignore=staticfiles --settings=config.test_settings
```

Git tracks the source `.po` files and the compiled `locale/ru/LC_MESSAGES/django.mo` and `djangojs.mo` files. Commit the matching pair for each change. Check the affected screens in English and Russian.

## Checks

Run at least these commands.

```bash
python manage.py test --settings=config.test_settings
python manage.py makemigrations --check --dry-run --settings=config.test_settings
```

Test settings ignore `.env`. To test PostgreSQL, explicitly set `DATABASE_URL` in the environment to point to a dedicated test server. Check production settings separately with the required environment variables and `DEBUG=False`.

```bash
python manage.py check --deploy --fail-level WARNING
python manage.py collectstatic --noinput
```

Follow the CI workflow for linting and dependency checks. The package audit compares versions against published advisories. Whether an issue affects a particular code path requires separate analysis. Keep warnings visible and avoid marking real regressions as `expectedFailure` to get a passing build.

For changes to access control, test signed-out users, viewers, editors, owners and users of another workspace. Cover direct URLs, the API, exports, media, forms, the admin site and foreign keys belonging to other workspaces. UUIDs alone do not establish authorisation.

For files and archives, cover size limits, format, corrupt files, path traversal, repeated imports and cleanup after failure. For QR labels, cover URL stability, camera failure, invalid or external codes and denied access. Test Cyrillic text and case handling on every supported database.

Check interface changes on a narrow screen, with a keyboard and at higher zoom. Make sure field labels are meaningful. Include manual accessibility checks alongside automated ones. Browser emulation alone cannot verify a real phone camera.

## Reporting problems

Include steps to reproduce, expected behaviour, the version and sanitised output. Omit secrets, complete inventory archives, storage addresses, photos of documents and database backups. For a potential vulnerability, agree on a private channel with the owner first. Keep real personal data out of public reports.

## Licence

The owner has yet to choose a project licence. Leave that decision to the owner. A historical badge does not establish an MIT licence. Retain all required notices and licences for third-party components.
