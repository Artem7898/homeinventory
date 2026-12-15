# HomeInventory audit response

[Русский](AUDIT-RESPONSE-ru.md)

This response draws on the owner's `homeinventory.pdf` and the 12 November 2026 audit of revision `cf6028e978a52565e5571562a22cefe4951697a0`. The PDF records the earlier results and recommendations. Its statement that “no files were changed” applies only to that stage of the audit. The subsequent update changed the project.

This document maps each recommendation to the changes and checks it calls for. Field trials, verification of third-party deployments and evidence of future demand still require separate work.

## Security and reliability

| Finding | Changes | What to verify |
|---|---|---|
| S1. Public catalogue and CSV | Authorisation, Workspace and Membership models, workspace-scoped queries and forms, private media delivery | Check anonymous access, accounts from a different workspace, substituted IDs, exports, the API, files and the admin interface |
| S2. has_delete_permission=True | Standard Django permissions combined with workspace roles | Staff with view permission alone cannot delete individual objects or invoke bulk deletion |
| S3. Production fallbacks and overly broad origins | A secure SECRET_KEY, exact hosts and origins, an HTTPS origin, explicit trust in the proxy and no silenced checks | Startup fails without a key. Check the deployment settings and the actual proxy separately |
| S4. Outdated dependencies | Django and library versions pinned in [requirements.txt](../requirements.txt), development tools in [requirements-dev.txt](../requirements-dev.txt) | Install with hash verification, run tests and migrations, then check both lists against published advisories again |
| S5. Inactive sign-in protection | Database-backed django-axes and a documented IP address policy | Repeated failed sign-in attempts trigger a lockout. Client-supplied X-Forwarded-For headers cannot override it |
| S6. CSV formulas | Consistent, safe serialisation of untrusted text cells | Check `=`, `+`, `-`, `@` and control characters in both user and admin exports |
| S7. Scanner use of innerHTML | Safe DOM APIs, QR origin and path checks, removal of calls to a nonexistent API | Check invalid, external, revoked and inaccessible codes, plus camera and network errors |

Each operator remains responsible for encrypting infrastructure secrets, configuring rate limits at the network edge and setting up backups with the chosen cloud provider. Sign-in rate limits alone do not provide multifactor authentication. The project makes no claim to support two-factor authentication or passkeys. Switching from numeric IDs to UUIDs still requires access checks.

## User workflows

| Finding or recommendation | Changes | Checks and limitations |
|---|---|---|
| QR links to localhost and a missing API | A canonical PUBLIC_BASE_URL, stable label routes and on-demand QR generation | Another computer or phone must be able to reach the configured origin. Test the physical camera separately |
| Error at `/api/` | A consistent, limited API with the reference to the missing ADMIN_URL removed | Check authorisation, valid JSON and the absence of unnecessary fields |
| Case-insensitive Cyrillic search | A normalised search field | Searching for “паспорт” finds “Паспорт” on both SQLite and PostgreSQL |
| Invalid filters caused HTTP 500 errors | Validated parameters and bounded results | Invalid IDs cause no server error, and the interface retains the selected filters |
| Missing QR codes or generation failures broke Item records | Saving an item no longer writes QR files. The item page handles missing codes | Users can open an item without a saved QR code and when generation fails |
| N+1 queries and unbounded results | select_related, pagination and query count checks | With 50 and 100 records, loading related objects should avoid linear growth in SQL query counts |
| No model for boxes | Workspace-specific containers and locations with movement history | Check moving a box, relationship integrity and conflicts between concurrent edits |
| Creation through the admin interface | User-facing forms for items, containers and locations | A regular editor can work without staff privileges |
| Zero prices and incomplete records | Distinct handling of 0 and None, accessible empty states | Check item pages with a zero price or missing photo or QR code, and searches with no results |
| Private, persistent media | Configurable MEDIA_ROOT and access-controlled delivery | Check DEBUG=False, restarts, redeployment, URLs belonging to another workspace, image limits and EXIF removal |
| No data portability | Catalogue ZIP with photos, safe import into a new workspace and separate full backups and restores | Check preview and confirmation, archive limits, path traversal, checksums and restoration |
| Lending items | A Loan model with checkout and return operations | Confirm one active loan per item, borrower membership in the workspace and safe handling of repeated returns |
| Sharing | Explicit publication of a public listing that the owner can withdraw | Only the public title and description appear. Personal notes, media and storage locations stay private |

A catalogue ZIP excludes accounts, memberships, active loans and the activity log. The copy receives new label IDs, so users need to print new labels. A full SQLite and media backup preserves these records and the original label IDs for a trusted operator to restore.

## Checks

Run the standard checks with these commands.

```bash
python manage.py test --settings=config.test_settings
python manage.py makemigrations --check --dry-run --settings=config.test_settings
```

Additional checks cover dependency advisories, linting, production settings, static asset collection, browser smoke tests and the selected database. The original repository contained zero tests. The earlier figures of “28 tests, 12 passed, 16 failed” describe an external audit suite run before the changes. Report the current project's test results separately.

Record the commit SHA and commands with the results of each run. A test in the repository provides no evidence that anyone ran it. A CI configuration alone cannot confirm a successful run on GitHub Actions.

## Work that still needs verification or a decision

- Household and workshop pilots, interviews, search success rates and evidence of demand.
- Field tests with a real Android or iOS camera, a printed label and the chosen printer.
- Verification of the actual Railway deployment, external PostgreSQL database and external backup storage.
- Full offline use and PWA synchronisation, AI and OCR, automated mailings and stock tracking. The PDF makes these features conditional on a demonstrated need.
- A public lending library. In addition to public listings, a functioning library needs group rules, moderation and a way to resolve loan disputes.
- A licence chosen by the project owner. Removing the misleading historical MIT badge grants no new licence.

The next product step is to [run a pilot and evaluate its usefulness](ROADMAP.md). The next operational step is to [verify deployment and recovery](DEPLOYMENT.md).
