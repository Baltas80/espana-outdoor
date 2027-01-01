# Public deployment configuration

The private builder remains locked to noindex; `release.py` generates a separate public candidate only with a verified public contact and approved legal identity. The public website uses static HTML, no payment, no affiliate tracking, no automated outbound messages. It provides contact links for voluntary inquiries. Old website page paths are retained with links to the new pages; no app changes.

Required protected GitHub Pages environment configuration (do not put actual values in this public repo or chat):
- Secrets: EO_LEGAL_NAME, EO_LEGAL_TAX_ID, EO_LEGAL_ADDRESS. EO_LEGAL_REGISTRATION optional if applicable.
- Variables: EO_CONTACT_EMAIL, EO_CONTACT_VERIFIED=yes, EO_LEGAL_APPROVED=yes.
- Approval means the owner reviewed what will be published, authorized the identity/contact disclosure and the legal pages, and confirmed the contact functions. Verify the legal pages with appropriate advice for the actual activity.

The branch variant of the existing `.github/workflows/web-pages.yml` supports manual dispatch on `web/pilot-2027`, or a deliberate new commit to `web-pilot/PUBLISH_REQUEST`. Adding the workflow itself does not trigger publication. Only the web branch can run the new deployment job, subject to existing GitHub Pages environment protections. Do not bypass these protections or edit the app workflows. DNS already points to GitHub Pages; preserve the exact domain CNAME. Use existing legacy deployment for rollback if needed.

The actual deployment cannot run until required config is present and the owner has authorized the publication. Tests exercise only synthetic data in a temporary directory, never publish it.

For affiliation, subscriptions, analytics and automated sales, connect approved service accounts and review privacy/terms separately before activating. Do not imply those conversions are active yet.
