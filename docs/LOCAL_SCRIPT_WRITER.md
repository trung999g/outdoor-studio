# KHUNG-style standalone Script Writer for Outdoor Studio

## Purpose
Runs **outside ChatGPT** on the user's Windows NVIDIA PC. Uses Ollama's local JSON-capable text model to write original story + continuous storyboard from verified RSS metadata only. Output is owner-scoped `creative_briefs` in Supabase, visible on https://outdoor-studio.onrender.com/creative-library.html. No script approvals. A separate Visual/Voicebox/FFmpeg worker can then process completed drafts; only the final MP4 needs user approval.

## Install
1. Install Ollama from https://ollama.com/download/windows
2. In PowerShell run `ollama pull qwen3:8b`; start Ollama. Use a smaller local model if VRAM is limited by setting `SCRIPT_MODEL`.
3. Confirm `ollama list` works.
4. In Windows **User environment variables**, set `SUPABASE_SERVICE_ROLE_KEY` to the actual backend key and `STUDIO_OWNER_ID` to the authenticated Supabase user UUID. Never paste either into ChatGPT, Git or a browser. Optional: `SUPABASE_URL` (defaults to this Studio's existing Supabase URL), `OLLAMA_URL` (defaults to localhost:11434), `SCRIPT_MODEL` (defaults qwen3:8b), `SCRIPT_MIN_HOURS` (defaults 1).
5. Check the latest `data/hourly_research.json` exists in the public repo from the hourly GitHub Action. This worker refuses to generate from snapshots older than 48 hours.
6. Run `python scripts/local_script_writer.py` once in PowerShell to verify Ollama, database and story continuity. No fees to OpenAI.
7. To schedule every hour, run `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install-script-writer.ps1`. Task Scheduler triggers every hour, including after you close ChatGPT, **only while Windows/Ollama are online and user session policy permits**.
8. If tasks fail after setting user environment variables, restart Task Scheduler's execution context or sign out and sign in so new variables are inherited.

## Outputs and status
- Every nonduplicate, successful script is stored privately under owner_id in `public.creative_briefs` with title, script, storyboard, source URLs, model, production notes.
- Each attempt logs a `public.agent_runs` record with `agent_key=script` and running/completed/failed; visible on the Studio agent map.
- Local status JSON: `%USERPROFILE%\OutdoorStudio\script_worker_status.json` (or `STUDIO_WORK_DIR`).
- If the RSS metadata is unchanged, worker skips creating duplicate drafts. If the model returns invalid scene continuity, the attempt fails instead of storing a fabricated storyboard.
- `Research Feed`: https://outdoor-studio.onrender.com/research-feed.html
- `Creative Library`: https://outdoor-studio.onrender.com/creative-library.html
- `Full flow`: https://outdoor-studio.onrender.com/agents.html

## Constraints
- Not automatically online from this code commit. Installation and running of local Ollama cannot be done from a cloud GitHub connector.
- Local Ollama output and JSON structure need validation and prompt tuning before unattended production.
- Researcher collects RSS titles/URLs, **not** visual analysis of the linked TikTok/YouTube video.
- No voice/video is produced by this Script Writer; Voicebox/ComfyUI/FFmpeg are separate workers.
- The existing GitHub Actions hourly OpenAI script is disabled unless ENABLE_PAID_AI is explicitly enabled; leaving it disabled and using local Ollama avoids OpenAI API charges.
