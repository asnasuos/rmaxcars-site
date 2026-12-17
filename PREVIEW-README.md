# R Max Auto Sales — DealerCenter replacement preview
Open preview/index.html via a static HTTP server. This is an isolated demo, not production. Sample records and edits are stored locally only. Never enter real customer data. No paid APIs.
## Live activation gate
Supabase read-only and postgres SQL connection both reported password authentication failures on Dec 16, 2026. No schema changes were applied. Restore connection, inspect existing database and confirm no collision, review and apply inventory-schema.sql, assign trusted app_metadata.rmax_admin=true to the verified dealership owner, verify RLS for anonymous/ordinary/admin sessions, then set config.live=true and redeploy to a separate preview. Do not change existing DNS or DealerCenter without approval.
Public inventory contains only public vehicle data. Photo support currently accepts HTTPS image URLs, not direct uploads. No finance application processing. Confirm contact information prior to launch. Login intentionally uses in-memory session only and requires re-login on refresh.
Browser smoke test: python test_preview.py (requires Python Playwright and working Chromium).
