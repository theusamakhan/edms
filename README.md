## EDMS – Document Management for Frappe / ERPNext

A Mayan-EDMS-style document management system as a Frappe app (works with Frappe/ERPNext **v15 and v16**, Python ≥ 3.10).

### Install

```bash
cd ~/frappe-bench
bench get-app <path-or-git-url-of-edms>
bench --site <site> install-app edms
bench build --app edms
```

Open **/app/dms** (full screen Documents app) or the **Documents** workspace. Give users the role **DMS User** (managers: **DMS Manager**).

### Feature map (Mayan EDMS → EDMS)

| Mayan EDMS | EDMS |
|---|---|
| Documents, files, versions, pages | DMS Document, DMS Document File, DMS Document Version (replace / append / keep, export version as PDF) |
| Document types (retention, stub pruning, quick labels, auto OCR, filename generator) | DMS Document Type |
| Metadata types (default, lookup, validators, parsers) | DMS Metadata Type |
| Cabinets (tree) | DMS Cabinet (tree) |
| Tags | DMS Tag |
| Favorites, Recently accessed / created | DMS Favorite, View Log |
| Check-in / check-out | DMS Checkout (+ expiry job) |
| Trash can, auto trash / delete | status Trashed + hourly retention job |
| Duplicates | checksum (SHA-256) based |
| Indexes (templates / instances) | DMS Index Template (Jinja) / DMS Index Node (tree) |
| Workflows (states, transitions, fields, actions, escalations) | DMS Workflow Template / DMS Workflow Instance |
| Smart links, Web links | DMS Smart Link, DMS Web Link |
| Sequences | DMS Sequence (`{{ dms_sequence_next('x') }}`) |
| Announcements | DMS Announcement |
| Signature captures | DMS Signature Capture |
| Sources: web form, watch folder, e-mail | Upload wizard, DMS Source (Watch Folder / Email Account) |
| Document parsing & OCR | text extraction (PDF, Office, e-mail, text) + optional Tesseract OCR |
| Comments, events | Frappe comments, version log, view log |
| Users, groups, roles, ACLs | Frappe User, Role, User Permission (e.g. per DMS Document Type), Share |
| Search / advanced search | full-text search (label, content, metadata, tags, file names) |
| Mailing | Frappe e-mail composer, workflow "Send Email" action |

Templates use Jinja; the document is available as `document` with `label, document_type, creation, metadata.<name>, tags, cabinets, content, …`.
Filter `dms_date('%Y')` formats dates.

### Import from Mayan EDMS
**DMS Mayan Import** (Setup → Import from Mayan): enter the server URL and credentials, press **Start Import**. Imports metadata types, document types, tags, cabinets, index templates, workflows and all documents (all files, metadata, cabinets, tags, comments). Re-running skips already imported documents.

### OCR
Install `tesseract-ocr`, `poppler-utils` and `pip install pytesseract` in the bench env, then enable OCR in **DMS Settings**.
