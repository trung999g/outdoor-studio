# FFmpeg skill references for Outdoor Studio

Reviewed on 2026-12-01. This file preserves project knowledge for future chats. The external repositories are references, not skills automatically installed in ChatGPT and not software that has been deployed to Outdoor Studio.

## Upstream references
- https://github.com/kajisho5/ffmpeg-skill (MIT): https://github.com/kajisho5/ffmpeg-skill/blob/main/SKILL.md and references/workflow.md, references/flags.md, references/gotchas.md.
- https://github.com/ychoi-kr/claude-ffmpeg-skill (MIT): https://github.com/ychoi-kr/claude-ffmpeg-skill/blob/main/SKILL.md

## Key learnings
**kajisho5/ffmpeg-skill** is an extensive local FFmpeg/Python toolkit with a machine-readable contract and MCP server. Operations include probe, cut/join, crop/reframe, graphics and subtitle overlay, audio mix and loudness, scene detection, multi-step render projects, checks, preview contact sheets, and platform exports. Current instructions require Python >=3.10 and FFmpeg >=6.1. Its multi-step workflow: source probe -> dry-run plan for complex jobs -> colour/cut/join/fit -> captions/overlays -> audio/loudness -> export -> platform checks -> output probe and visual contact-sheet review. Keep originals and reduce re-encoding where possible. Check keyframe cuts, variable frame rates, HDR colour, clipping, Vietnamese fonts and platform safe zones. GPU acceleration is optional and host dependent.

**ychoi-kr/claude-ffmpeg-skill** is a practical FFmpeg command cookbook (FFmpeg >=4): MP4/WebM/MOV conversion, H.264/AAC, crop/padding to portrait 9:16, CRF compression, concatenation via demuxer/filter, thumbnails, subtitles, GIF palette, audio extraction/mixing and social export. Prefer stream copy only where streams are compatible; for web MP4 use faststart when appropriate. Platform length/size examples are not current authoritative platform limits.

## Outdoor Studio architecture decision
Single niche reference: https://www.youtube.com/@ashkan.a.k.1/shorts . Research format only; create original content and do not copy others' footage.

Story/script -> scene clips and narration -> isolated FFmpeg render worker -> private MP4 -> technical/visual QC -> human approval -> automatically allocated daily publishing slot -> authorized YouTube/TikTok worker -> first-party analytics.

Render Static Site hosts frontend only, not video encoding. Prefer Windows NVIDIA worker or a separately cost-reviewed CPU backend, with cloud queue, protected assets and secure upload. Do not assume NVIDIA GPU on Render/GitHub hosted runners.

Proposed editable output profile for short-form video: portrait 1080x1920 (9:16), H.264, yuv420p, AAC, MP4 with faststart, 30 fps unless project/source demands otherwise. Verify current destination requirements before each export. Captions after reframing, keep safe-zone margins, check loudness and true peak, verify using ffprobe and contact sheets.

## Work still needed
1. Review/pin exact upstream version and dependencies before installing or executing any third-party scripts; never auto-run copied install commands.
2. Build authenticated render-job format with stable IDs, asset provenance, timeline and audio parameters, output profile, progress, retry and idempotency fields.
3. Create/render/test worker on Windows NVIDIA; handle fallback CPU encoding and validate user-controlled paths to avoid command injection.
4. QC media metadata, black frames/silence, caption placement, file size, originality/rights and AI disclosure. Do not overwrite original media.
5. Save to private Supabase video storage, observing Free 50MB per-object upload constraints; set video status ready only after successful QC.
6. Require final dashboard approval before the existing fixed-slot auto-publishing queue; OAuth and secrets stay server-side.
7. Track rendered outputs and publishing/analytics outcomes.

## Reminder
In future Outdoor Studio video work, read this file and check the upstream SKILL.md for updated behavior. This file documents learned techniques and design decisions, not a claim that the external skills or FFmpeg render worker were installed.
