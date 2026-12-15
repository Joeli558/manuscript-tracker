# Manuscript tracker

Standalone, dependency-free Chinese manuscript tracker for GitHub Pages. Independent repository: `Joeli558/manuscript-tracker`. Publish its root to GitHub Pages at `/manuscript-tracker/`. No existing website or notebook is modified.

Only active submissions appear. Rejected, accepted, withdrawn and unfinished transfer drafts are excluded. External review is distinguished from editor assessment and received revisions. Statuses are dated mail snapshots, with links to the publisher for current progress.

`data.enc.json` contains an AES-256-GCM encrypted dataset. Its key is supplied in the owner's private URL fragment (`#key=…`), never in this repository or in HTTP request parameters. Outbound links use `no-referrer`. No external scripts, analytics, fonts or publisher scraping are used. Use HTTPS and protect the full personal URL as a bearer secret.

The open page re-fetches the encrypted dataset every minute and when the tab becomes visible. The separate Gmail event automation updates the remote ciphertext when authoritative status messages arrive. There is no browser credential or mailbox credential embedded in the site.

Source schema: `schemaVersion: 1`, unique `revision`, `verifiedThrough` (mail-check date), `records` (active), `excluded` (anti-resurrection decisions). Each record has ID, journal, title, optional short title, manuscript, normalized status, note, confirmedAt, trackingUrl, loginRequired and dated sources. Supported active status keys: under_review, with_editor, submitted, revision_submitted, review_complete, decision_pending, revision_requested.

Encryption envelope: `{version:1, algorithm:"AES-GCM", iv:<base64url>, ciphertext:<base64url>}`. IV is 12 random bytes; additional authenticated data is UTF-8 `binghong-paper-tracker-v1`; ciphertext includes the 16-byte GCM tag. Always generate a fresh IV. Keep the same private key when publishing a new revision, so existing bookmarks continue working.

Management changes are encrypted in localStorage and clearly labeled as local; encrypted backup import/export supports another device. Server updates are authoritative when their confirmation date is newer or the same; excluded manuscript IDs cannot reappear through stale local records. A user can remove an item locally. Gmail automation updates the shared server dataset.

For local development, serve this directory with `python -m http.server 8765 --bind 127.0.0.1`. Use the private URL key from the owner's saved configuration. Never commit the key, plaintext records, mail bodies or password-reset/account-creation links.
