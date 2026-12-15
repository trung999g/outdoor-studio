# Outdoor Studio: YouTube + TikTok OAuth / upload workers / analytics

Status: infrastructure and starter code deployed. **Not connected to real social accounts and not production-verified.** No social credentials are committed to the repository.

## 1. What is already installed
- Frontend: `/social.html`, `/publish.html`, `/analytics.html`
- Supabase Edge Functions: `social-oauth` (start/callback), `social-control` (owner-controlled settings and opt-in).
- Private Supabase Storage bucket `video-renders`, 50 MB per file, authenticated owner folder only.
- Tables: `niche_profile`, `social_publish_settings`, `scheduled_posts`, `social_oauth_states`, `social_oauth_tokens`, `social_video_metrics`.
- GitHub Actions: `social-publisher.yml` every 30 minutes, `social-analytics.yml` daily. Schedules are best effort and not exact to the minute.

## 2. Secure environment variables
Configure in Supabase Dashboard → Edge Functions → Secrets (never in a public GitHub file):
- `GOOGLE_YOUTUBE_CLIENT_ID`
- `GOOGLE_YOUTUBE_CLIENT_SECRET`
- `TIKTOK_CLIENT_KEY`
- `TIKTOK_CLIENT_SECRET`
- `SOCIAL_TOKEN_ENCRYPTION_KEY` (32 random bytes encoded base64url, same value in Actions)

In GitHub repo → Settings → Secrets and variables → Actions, create:
- `SUPABASE_SERVICE_ROLE_KEY` (server only)
- `SOCIAL_TOKEN_ENCRYPTION_KEY` (same as Supabase)
- `GOOGLE_YOUTUBE_CLIENT_ID`
- `GOOGLE_YOUTUBE_CLIENT_SECRET`
- `TIKTOK_CLIENT_KEY` and `TIKTOK_CLIENT_SECRET` for TikTok analytics.

Do not put any of these in `index.html`, frontend JavaScript, public repo or chat. The existing `sb_publishable_...` key is meant to be public; service_role is NOT.

To generate an encryption key on your own PC with Python:
```python
import base64, secrets
print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode().rstrip('='))
```
Treat this printed value as a secret. Keep a secure backup. If lost, existing encrypted social connections will require reconnecting.

## 3. YouTube OAuth app
1. In Google Cloud Console enable **YouTube Data API v3** and **YouTube Analytics API** on a Google Cloud project.
2. Create Web application OAuth client, configure OAuth consent/testing audience and test user if needed.
3. Authorized JavaScript origin: `https://outdoor-studio.onrender.com`.
4. **Authorized redirect URI for social publisher** (different from Supabase Auth sign-in):
   `https://seuechmkcchugdatufus.supabase.co/functions/v1/social-oauth/callback`
5. Scopes: `youtube.upload`, `youtube.readonly`, `yt-analytics.readonly`. Google may require verification for sensitive scopes before broader rollout.
6. Put client ID and secret into Supabase Edge Function secrets and GitHub Actions secrets, then sign into the Studio dashboard, visit Social Config → Save settings → Connect YouTube OAuth.

The **dashboard Google login** is separate and uses:
`https://seuechmkcchugdatufus.supabase.co/auth/v1/callback`.
Both redirects must be configured for their respective OAuth clients.

## 4. TikTok connection and scheduling

1. In [TikTok for Developers](https://developers.tiktok.com/), set up an app with Login Kit and Display API for profile and video statistics.
2. Register this exact web redirect URI in Login Kit.
   `https://seuechmkcchugdatufus.supabase.co/functions/v1/social-oauth/callback`
3. Add the approved TikTok app's `TIKTOK_CLIENT_KEY` and `TIKTOK_CLIENT_SECRET` in Supabase Edge Function Secrets. Keep the existing `SOCIAL_TOKEN_ENCRYPTION_KEY` used for connected accounts.
4. In Outdoor Studio, sign in with Google, open Social Config, and choose **Kết nối OAuth TikTok**. Authorize `user.info.basic` and `video.list` in TikTok.
5. Save two posting slots in Vietnam time. Upload an MP4 to a video project, then approve the current MP4 on the Dashboard.
6. From the Studio queue, download the approved MP4 and open [TikTok Studio](https://www.tiktok.com/tiktokstudio/upload). In the eligible TikTok account, upload the MP4, set the caption and privacy, and confirm the schedule with the corresponding time zone.
7. After TikTok confirms, choose **Ghi nhận đã hẹn lịch** on the queue row. This records your confirmation locally. TikTok Studio handles publication at the time you selected.

TikTok documents its native Video Scheduler for eligible accounts. Its developer guidelines restrict Direct Post to applications intended for a wide audience. See the [native scheduler guide](https://ads.tiktok.com/business/en-US/blog/introducing-video-scheduler-now-you-can-plan-tiktoks-in-advance) and [Content Sharing Guidelines](https://developers.tiktok.com/docs/en/content-sharing-guidelines).

## 5. YouTube publishing and analytics workflow
1. Create a studio and video project in the dashboard.
2. Open `publish.html`, select the video project and upload your own MP4 (<=50 MB).
3. Confirm rights + quality. This saves the private render and writes a per-video publish approval.
4. In `social.html`, set an upcoming date/time (Asia/Ho_Chi_Minh) for YouTube.
5. After YouTube OAuth successfully connects, **explicitly enable public publishing** in Social Config.
6. If all checks pass at the next scheduler tick, `social_publisher.py` downloads the owned file and uploads via the YouTube resumable videos.insert API with public visibility; writes the YouTube video ID and publication record.
7. `social_analytics.py` collects owned YouTube views/likes/comments and optional watch metrics. Metrics snapshots are viewed in `analytics.html`.

There is NO guarantee the GitHub scheduler runs at the exact configured minute. Current implementation uses every 30 minutes; for exact scheduled publishing, use a dedicated reliable queue/worker and YouTube publishAt after upload. Current implementation does not do that.

## 6. Testing checklist before switching on
- Dashboard Google login completes without HTTP 400.
- OAuth connections complete, and Edge Function logs have no token exchange errors.
- Video upload and owner-specific RLS work.
- MP4 plays and rights are confirmed.
- Settings show YouTube connection_status=connected.
- Worker runs with secrets on a *private test channel/video* first. Verify external video ID and privacy status manually.
- Analytics snapshot matches public platform counts, allowing for API reporting delays.
- Monitor free tier storage quotas, GitHub Actions minutes, API quotas; never enable billing without reviewing costs.

## 7. Security and operational limitations
- Publishing is disabled by default. All social tokens stay encrypted server-side; do not send secrets to browser.
- Protect GitHub Actions workflow permissions; only trusted contributors should be able to change workflows/scripts.
- The basic worker does not guarantee exactly-once delivery if YouTube acknowledges an upload but the database write fails. Do not retry blindly; reconcile YouTube channel upload list before restarting failed jobs.
- The TikTok queue records the owner’s scheduling confirmation. Check TikTok Studio for the actual schedule and outcome.
- Small files (<50 MB) are feasible with current free-tier storage. Larger videos need a different storage path/provider and a tested resumable upload method.
- Keep OAuth permissions limited to only what is required and rotate/revoke if compromised.
