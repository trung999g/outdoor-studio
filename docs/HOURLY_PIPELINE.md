# Outdoor Studio — Hourly autonomous pipeline (free-first)

## What runs now / what does not
- GitHub Actions `.github/workflows/hourly-niche-monitor.yml`: **scheduled every hour at minute 17 UTC**, reads Google News RSS metadata for Outdoor Cooking. Snapshot visible at `/research-feed.html`. GitHub Actions schedules are best-effort, not guaranteed exact minute.
- `Outdoor Studio Creative Refresh` runs on the repository's standard GitHub runner at 08:23 and 14:23 Vietnam time. It reads publisher RSS on its own schedule, filters out used sources and tries up to one private draft per Vietnam calendar day. The second check can recover a failed morning run. A run with no suitable new source leaves existing drafts intact. The Qwen CPU model runs on the runner, with no paid inference API.
- `scripts/local_video_worker.py`: code is present and uses Voicebox (voice), ComfyUI (visual), FFmpeg (MP4). Requires a running Windows GPU PC and a tested exported ComfyUI *video* API workflow. It is not an available cloud GPU service, nor confirmed installed on the user's PC.
- Final MP4 upload is **ready**, not approved or published. User manually approves the finished file in the Studio Dashboard. Publisher still needs independent operational verification.

## View
- Research feed (public RSS titles and links only): https://outdoor-studio.onrender.com/research-feed.html
- Scripts + storyboard (login required, Supabase owner rows): https://outdoor-studio.onrender.com/creative-library.html
- Hourly flow status: https://outdoor-studio.onrender.com/agents.html
- Final video approval: https://outdoor-studio.onrender.com/

## Scheduled writer and manual checks

See [Creative Refresh runs](https://github.com/trung999g/outdoor-studio/actions/workflows/studio-creative-refresh.yml) for completion, lack of suitable sources, or errors. The free job uses a short-lived GitHub OIDC token accepted only for this repository, workflow and main branch. The Supabase Edge Function `studio-draft-sync` scopes all reads and inserts to the existing owner's private draft library. The deployment-specific `owner.generated.ts` is supplied only when deploying the function. The writer pulls the ingredients from a publisher's structured recipe data before generating, then checks the story beats, source ingredients and knife-hand continuity before saving. Drafts still need editorial review.

A public GitHub repository's schedule is disabled after 60 days without repository activity. If that happens, [re-enable the workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows) and use **Run workflow** for a manual check. It still enforces the one-draft-per-day limit.

## Optional legacy cloud creative API
GitHub repository -> Settings -> Secrets and variables -> Actions:

**Secrets (values are sensitive):**
- `OPENAI_API_KEY` (separate from Supabase Edge Function secret; must be added in GitHub if using GitHub Actions)
- `SUPABASE_SERVICE_ROLE_KEY`
- `STUDIO_OWNER_ID` — UUID of an account in Supabase Auth, not email or password
**Variable:**
- `ENABLE_PAID_AI` = `true` **only after** agreeing to API costs and setting provider spend limits. Otherwise leave unset/false.
- `OPENAI_MODEL` = an accessible model validated for the API project, e.g. `gpt-5-mini`; models and their billing differ from ChatGPT.

No API key should ever be shared in chat, logs, browser code, or committed. The single-user cron worker must not run with public PR code. Generated scripts are original proposals; RSS headlines are only *signals*, NOT video shot observations.

## Windows / NVIDIA worker (every hour, separately)
1. Install FFmpeg and confirm `ffmpeg -version` and `ffprobe -version`.
2. Install Voicebox from https://voicebox.sh/ and start it. Create a **voice profile** you have rights to use, test speech, and copy the profile ID from `GET /v1/audio/voices`. For narration, the worker requires a profile that advertises `vi` or `vi-VN`; listen to confirm the voice is male before setting `VOICEBOX_VOICE`. Local OpenAI-compatible endpoint is `http://127.0.0.1:17493/v1/audio/speech`. The app needs to remain running.
3. Install ComfyUI and a locally runnable video model. Suggested free-first: Wan2.2 TI2V 5B (approx. 8 GB VRAM with offloading per official docs; subject to GPU). Use ComfyUI -> Workflow -> Export (API format). Ensure output node saves MP4 video. Put the exported file in `config/comfyui-video-api.json`. Set the node ID that has an editable text input to `COMFYUI_PROMPT_NODE`.
4. Set persistent Windows **user environment variables**: `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `STUDIO_OWNER_ID` (same as above); `VOICEBOX_VOICE` (verified Vietnamese male profile ID), optional `VOICEBOX_URL`, `COMFYUI_URL`, `COMFYUI_WORKFLOW`, and `STUDIO_AMBIENCE_FILE` pointing to original/licensed recording of outdoor sounds for silent cooking ASMR scenes. The script refuses to fake ASMR with silence. Do NOT include secrets in the repo.
5. Run once in a terminal: `python scripts/local_video_worker.py`. When dependencies are missing, the worker reports **blocked** and never uploads a fake MP4.
6. From PowerShell: `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install-local-worker.ps1`. This registers a Windows Task Scheduler job that attempts production every hour. The machine, Voicebox and ComfyUI must remain available. A desktop PC cannot fulfill independent 24/7 service if sleeping/off.

Safety: don't clone a real person's voice without permission; use original or licensed footage, audio and model assets. ComfyUI workflow/model licenses vary. Use controlled, safe fire scenes, do not misrepresent generated footage as footage of a real event.

## Editorial and editing contract

Read [AGENTS.md](../AGENTS.md) for the shared writing, shot, transition and audio rules. The optional GitHub writer loads this file with public-web and RSS research snapshots. The production worker times new narration by storyboard shot and can mix a licensed ambience bed under it; the Creative Library shows scene narration and transition notes.

## Known limitations
- The AI script currently is not a video-by-video analysis of TikTok. There is no licensed source video ingestion or visual/audio reference analyzer yet.
- The legacy hosted-API script remains optional and outside the scheduled writer. RSS and draft schedules run independently. GitHub schedules are best effort.
- Local worker is a first integration adapter, not a deployed GPU worker; exact ComfyUI node IDs and API outputs need configuration and an end-to-end test on the user's NVIDIA PC.
- No proof of a completed AI-generated MP4 or active production task until a real result exists.
