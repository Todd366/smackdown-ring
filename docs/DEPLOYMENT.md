# Vercel + Render + Supabase deployment

The UI is built as static files for Vercel. The existing Python HTTP server runs on Render; Supabase stores the authoritative state, journal, authorization data, and uploaded artifacts. Render's local directory is only a disposable cache, so the checked-in Blueprint uses the free service plan and does not require a disk. The Supabase service-role key belongs only in Render's secret environment.

## 1. Prepare Supabase

1. Create a Supabase project.
2. In the SQL Editor, run `supabase/migrations/202612190001_ring_storage.sql`.
3. Copy the project URL and the `service_role` API key from the project's API settings. Do not use the `anon` key for the backend and do not put the service-role key in Vercel.

The migration creates private tables and a private `ring-artifacts` bucket. API access from the application uses the service key; no public RLS policies are created.

If you already have ignored local runtime files, back up that data directory and run `ops/migrate_to_supabase.py` on the machine that has those files before deploying the Render service. Set `RING_DATA_DIR`, `SUPABASE_URL`, and `SUPABASE_SERVICE_ROLE_KEY` in that shell environment. The command refuses to run if Supabase already contains ring data.

## 2. Deploy the Python API on Render

1. In Render, create a Blueprint from this GitHub repository and use the checked-in `render.yaml`.
2. Configure `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` as secret environment values.
3. Set `RING_FOUNDER_PARTICIPANT_ID` to the participant ID you plan to use for the founder, for example `SYS-FOUNDER`.
4. Save the Blueprint settings and deploy. The manifest configures the service to bind to Render's port and use `/tmp/smackdown-ring` as a disposable cache.

Render generates `RING_ADMIN_TOKEN`; retrieve it only from the Render service's environment settings. The health check should pass at `/health`.
Render's free service may sleep when idle, so the first request can be delayed. Upgrade the service plan later if you need it always available; Supabase remains the durable store either way.

## 3. Deploy the UI on Vercel

1. Import the same GitHub repository as a Vercel project, using the repository root as the project root.
2. Keep the configured build command `python3 scripts/build_vercel.py` and output directory `dist`.
3. Add `RING_API_URL` in the Vercel project's environment variables, set to the Render service's HTTPS origin (for example `https://smackdown-ring-api.onrender.com`, with no path or trailing slash).
4. Deploy. The build extracts the UI from `app.py`; `/api/config.js` provides the API origin to the browser without exposing any Supabase secret.

After deployment, set `RING_ALLOWED_ORIGINS` in Render to the exact Vercel production origin, such as `https://smackdown-ring.vercel.app`. Add exact preview origins only if needed; comma-separate them. Wildcards are not supported. Redeploy/restart the Render service after changing this setting.

## 4. Bootstrap the founder

1. Open the Vercel site's `/join` page and register the founder ID configured in Render.
2. Approve that participant using the admin token from Render.
3. Copy the one-time participant API key from the approval result into the main page's participant-key field. Keep it private.

Registration is open, but registered participants cannot read or write ring data until an administrator approves them. Approval rotates credentials; an approved key is shown once.

## Data migration and operating limits

When Supabase is configured, the application imports an existing local snapshot and journal into Supabase on first startup if the remote records are empty. Existing local artifact files are copied to the private bucket, and newer journal entries are replayed if a snapshot update was interrupted. The GitHub repository does not contain ignored runtime data. If your existing data is only on another device, export and back it up before deployment; this setup does not automatically transfer that device's local files.

The service is single-instance and not designed for horizontal scaling: its in-memory state and local journal mirror assume one writer. Supabase is authoritative for snapshots/journal/auth and artifact bytes; local backups and project workspaces are disposable caches. Participants with read permission share access across rooms; this is not yet a multi-tenant/private-room deployment.
