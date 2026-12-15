# HomeInventory roadmap

[Русский](ROADMAP-ru.md)

This plan draws on the technical and product review of 12 November 2026 and the owner's goal of serving households, small teams and community groups. It distinguishes the core product, the work needed to validate it and ideas for later exploration.

## Product principle

“Help people know what they own, where it is and who has it, while keeping them in control of their data.”

People can contribute to their communities while keeping household possessions and addresses private. A single catalogue can support several ways of sharing items, each with explicit access rules and procedures. Prioritise a short list of required fields and a simple interface.

## What to verify in the current release

| Area | Expected outcome |
|---|---|
| Private workspaces | Users can only access records, files and exports from authorised workspaces. Related records belong to the same workspace. |
| Roles | Viewers read the catalogue, editors work with items and owners manage members and public listings. |
| Containers and locations | Each item's storage path is clear. Moving a container records the move without requiring individual edits to every item inside it. |
| Mobile entry | Members with editing rights can create and edit records through regular forms without staff privileges. |
| QR codes and labels | Labels provide a stable link and a short code. Scanning handles errors and respects access rules. |
| Loans and returns | An item can have only one active loan. Recording a return twice is safe. |
| Public listings | A listing exposes only the fields explicitly published. The owner can withdraw it. |
| Transfers and backups | A workspace transfer leaves the original access rights behind. An operator can restore a consistent backup. |
| Operations | The project uses a supported Django release, pinned dependencies, CI, production settings and persistent private media storage. |

Automated tests check the rules enforced by the application. Readiness for each installation also depends on TLS, storage volumes, the database, backups, a real phone and printed labels.

## Next step for validating usefulness

A pilot requires real people who agree to take part. Implementing the models alone provides no evidence of adoption. Report only observed results.

1. Conduct 8–12 interviews about the last time someone looked for, lost or lent an item. Go beyond asking whether people like the idea.
2. Recruit 5–8 households and small workshops to use their own items in a workspace for 2–4 weeks.
3. Test the full sequence. Add a box with items, print a label, have a second member scan it, find the item, move it and restore the archive.
4. In workshops, also test checkout, identifying the current borrower, returns and disputes.

The following targets and measurements are proposals. Pilot results are still pending.

- Create a container and five records without help in at most 10 minutes.
- Open the correct record from a label in under 30 seconds in at least 90% of pilot attempts. Track camera and network failures separately.
- Find a preselected real item in a median time of under 30 seconds, accounting for failed attempts.
- After a month, check a random sample of storage locations for accuracy and investigate discrepancies.
- In workshops, measure the time needed to check items out and back in, and the proportion of items whose current holder is unknown.

Keep details of personal belongings, addresses and photos of documents out of analytics. Household searches can be infrequent, so daily active users are a poor primary measure of usefulness.

## Community lending library

A public listing is a first step. Serving people outside the group also requires group rules, onboarding, moderation, a way to raise concerns and a process to resolve disputed loans. Share contact details and the precise handover location only through an agreed process outside the inventory catalogue.

Test what happens when access is withdrawn, a member leaves, an item is lost or people's expectations differ. Offer professional insurance, guarantees of an item's condition or warehouse management only when supporting processes are in place.

## Features that depend on evidence of need

### Offline use

Prioritise this if unreliable connections prove to be a problem. Start with saved drafts, a clear sync status and recovery after interruptions. Full synchronisation requires conflict resolution, protection of local copies and clear rules for sign-out and access revocation.

### OCR and AI

Offer optional name and category suggestions or receipt recognition. Users confirm the result. Obtain informed consent before sending any photo to an external provider. Never invent a price or warranty. Manual entry must work without AI. First establish whether data entry is a barrier. After implementation, measure time saved and cost per request.

### Notifications and additional inventory features

Introduce return and maintenance reminders if pilot participants ask for them, respecting individual preferences. Consumables, stock levels, purchasing and integrations require a separate model of stock movements. A quantity field alone cannot support warehouse management.

## Keeping the project sustainable

Before a public community release, the owner should choose a licence, participation rules and a support model. Self-hosting, paid hosting and community benefit can coexist if everyone understands the costs of storage, backups and maintenance.

A maintainable modular Django monolith fits the project's scale. Introduce microservices, Kubernetes, a vector database or a separate native app only when measurements justify them. New features should simplify a real task and keep the effort of maintaining a catalogue low.
