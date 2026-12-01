# Outdoor Studio

## Live website

**https://outdoor-studio.onrender.com**

The existing Render Static Site deploys automatically from this repository's
`main` branch. Supabase project `outdoor-studio` provides authentication and
database storage on its Free organization plan. These account connections and
the running site were checked on 2026-12-01 (UTC).

`render.yaml` uses `runtime: static` without a `plan` field, as required by
Render's Blueprint specification. No paid web service, worker, disk, or database
is created by this configuration. Free hosting remains subject to provider
usage allowances.

Cloud-based video production workspace. This is an initial MVP, **not** a working video generator or automatic publisher yet.

## Current features
- Google sign-in via Supabase OAuth (requires Google Cloud configuration)
- Separate user-owned studios and video projects
- Draft scripts, video statuses, review and approval queue
- Supabase RLS for user-owned data
- Production/provider integration placeholders (no paid API calls)

## Hosting for $0 on Render
1. In https://dashboard.render.com/ choose **New > Static Site**.
2. Connect `trung999g/outdoor-studio` and branch `main`.
3. Build Command: `echo "Static site ready"`.
4. Publish Directory: `.`.
5. Confirm the service is a **Static Site**, not a paid Web Service. Check the pricing displayed before deploying.
6. Save the resulting `https://YOUR-SITE.onrender.com` address.

## Enable Google login
1. Open [Google Auth Platform](https://console.cloud.google.com/auth/overview) and set up consent screen. Use a **Web application** OAuth client.
2. In Google **Authorized JavaScript origins**, add your actual Render origin, e.g. `https://YOUR-SITE.onrender.com`.
3. In Google **Authorized redirect URIs**, add exactly `https://seuechmkcchugdatufus.supabase.co/auth/v1/callback`.
4. In [Supabase Google Auth settings](https://supabase.com/dashboard/project/seuechmkcchugdatufus/auth/providers), enable Google and enter the Google OAuth **Client ID** and **Client Secret** there, **never in GitHub**.
5. In [Supabase URL Configuration](https://supabase.com/dashboard/project/seuechmkcchugdatufus/auth/url-configuration), set Site URL to your actual Render URL and add the same URL with `/` to allowed Redirect URLs.
6. Test login in a private browser window. For OAuth test mode, add your Google account to the test users list.

## Security and spending
- Frontend embeds only the public Supabase publishable key; never publish service role or provider credentials.
- Supabase project organization is on the Free plan as verified on 2026-12-01.
- Render Static Site has a free tier, subject to provider limits; watch usage and avoid paid upgrades.
- No background video generation, paid model APIs, or publish-to-social integration has been activated.
- For production rollout, add automated end-to-end tests, stricter permissions for approval records, monitoring, and a secure secret store.

## Local development
From the root, run a local static HTTP server (`python -m http.server 8080`), then visit `http://localhost:8080`. Add the localhost origin and redirect URL to your Supabase allow list for local OAuth tests.
