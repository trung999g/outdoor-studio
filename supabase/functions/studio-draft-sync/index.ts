import { createRemoteJWKSet, jwtVerify } from "npm:jose@6.1.3";
import { ownerId } from "./owner.generated.ts";

const issuer = "https://token.actions.githubusercontent.com";
const audience = "outdoor-studio:creative-drafts:seuechmkcchugdatufus";
const repo = "trung999g/outdoor-studio";
const workflow = `${repo}/.github/workflows/studio-creative-refresh.yml@refs/heads/main`;
const keys = createRemoteJWKSet(new URL(issuer + "/.well-known/jwks"));
const allowedHosts = new Set(["www.freshoffthegrid.com", "www.campingforfoodies.com"]);
const shotFields = ["action", "camera", "state_before", "state_after", "image_prompt", "visual_prompt", "sound_prompt", "voiceover", "transition"];
const fitFields = ["opening_image", "observable_motion", "visible_result", "edit_cue"];
const response = (data: unknown, status = 200) => Response.json(data, {
  status,
  headers: { "Cache-Control": "no-store" },
});
const isText = (x: unknown, max = 2400) => typeof x === "string" && x.trim().length > 0 && x.length <= max;
function sourceKey(value: unknown) {
  if (!isText(value, 600)) return null;
  try {
    const url = new URL(String(value));
    if (url.protocol !== "https:" || !allowedHosts.has(url.hostname) || url.port ||
        url.username || url.password || url.pathname === "/" || url.search || url.hash)
      return null;
    return url.origin + url.pathname.replace(/\/+$/, "") + "/";
  } catch { return null; }
}
async function dayKey() {
  const local = new Date(Date.now() + 7 * 3600 * 1000).toISOString().slice(0, 10);
  const hash = new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`studio-creative:${ownerId}:${local}`)));
  hash[6] = (hash[6] & 15) | 128;
  hash[8] = (hash[8] & 63) | 128;
  const h = Array.from(hash.slice(0, 16), (b) => b.toString(16).padStart(2, "0")).join("");
  return [h.slice(0,8),h.slice(8,12),h.slice(12,16),h.slice(16,20),h.slice(20)].join("-");
}
async function authorize(req: Request) {
  const header = req.headers.get("Authorization") ?? "";
  if (!header.startsWith("Bearer ") || header.length > 12000) return false;
  try {
    const { payload } = await jwtVerify(header.slice(7), keys, {
      issuer, audience, algorithms: ["RS256"], requiredClaims: ["exp", "iat", "sub"], maxTokenAge: "10 minutes",
    });
    return payload.sub === 'repo:trung999g@173448622/outdoor-studio@1479312846:ref:refs/heads/main' &&
      payload.repository_id === "1479312846" && payload.repository_owner_id === "173448622" &&
      payload.workflow_ref === workflow && payload.ref === "refs/heads/main" &&
      ["schedule", "workflow_dispatch", "push"].includes(String(payload.event_name));
  } catch { return false; }
}
function normalize(body: any, id: string) {
  const link = sourceKey(body?.source_url);
  if (!link || !isText(body?.title, 200) || !isText(body?.script, 15000) ||
      !Array.isArray(body?.storyboard) || body.storyboard.length < 8 || body.storyboard.length > 12 ||
      !fitFields.every((key) => isText(body?.visual_fit?.[key])))
    throw new Error("invalid brief");
  let elapsed = 0;
  let last = "";
  const storyboard = body.storyboard.map((shot: any, i: number) => {
    if (!shot || !shotFields.every((key) => isText(shot[key])) ||
        !Number.isInteger(shot.seconds) || shot.seconds < 3 || shot.seconds > 12 ||
        (i && shot.state_before.trim() !== last)) throw new Error("invalid storyboard");
    const start_seconds = elapsed;
    elapsed += shot.seconds;
    last = shot.state_after.trim();
    const n = String(i + 1).padStart(2, "0");
    return { ...Object.fromEntries(shotFields.map((key) => [key, shot[key].trim()])),
      shot_id: "S"+n, story_beat_id: "B"+n, seconds: shot.seconds, start_seconds, end_seconds: elapsed };
  });
  if (elapsed < 56 || elapsed > 90) throw new Error("invalid duration");
  return { id, owner_id: ownerId, niche: "Outdoor Cooking ASMR", title: body.title.trim(), script: body.script.trim(),
    source_urls: [link], storyboard, status: "draft", model: "Qwen3-4B-Instruct-2507 (GitHub CPU)",
    production_notes: {
      generated_by: "studio_daily_creative",
      visual_fit: Object.fromEntries(fitFields.map((key) => [key, body.visual_fit[key].trim()])),
      narration: storyboard.map((shot: any) => shot.voiceover).join("\n"),
      research_evidence: "publisher_recipe_metadata; recipe variation proposed; editorial review pending",
      voice_provider: "voicebox", voice_locale: "vi-VN", voice_gender: "male",
      voice_verification: "pending_compatible_profile", final_video_approval_required: true,
    },
  };
}
Deno.serve(async (req: Request) => {
  if (req.method !== "GET" && req.method !== "POST") return response({ error: "method" }, 405);
  if (!await authorize(req)) return response({ error: "unauthorized" }, 401);
  const key = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  const project = Deno.env.get("SUPABASE_URL");
  if (!key || !project) return response({ error: "storage_config" }, 503);
  const draftId = await dayKey();
  const endpoint = project + "/rest/v1/creative_briefs";
  const headers = { apikey: key, Authorization: "Bearer " + key, "Content-Type": "application/json" };
  const q = new URLSearchParams({ select: "id,source_urls", owner_id: "eq." + ownerId });
  const consumed = new Set<string>();
  let saved = false;
  try {
    for (let offset=0;;offset+=500) {
      const batch = new URLSearchParams(q);
      batch.set("offset", String(offset));
      batch.set("limit", "500");
      batch.set("order", "id.asc");
      const current = await fetch(endpoint + "?" + batch, { headers, signal: AbortSignal.timeout(8000) });
      if (!current.ok) return response({ error: "storage_read" }, 502);
      const existing = await current.json() as Array<{ id: string; source_urls: unknown[] }>;
      saved ||= existing.some((row) => row.id === draftId);
      for (const row of existing) for (const url of (row.source_urls ?? [])) {
        const link = sourceKey(url);
        if (link) consumed.add(link);
      }
      if (existing.length < 500) break;
    }
    if (req.method === "GET") return response({ saved_today: saved, used_sources: [...consumed] });
    if (saved) return response({ outcome: "already_saved", id: draftId });
    const raw = await req.text();
    if (new TextEncoder().encode(raw).length > 100000) return response({ error: "body_limit" }, 413);
    let draft;
    try { draft = normalize(JSON.parse(raw), draftId); }
    catch { return response({ error: "invalid_draft" }, 422); }
    if (consumed.has(draft.source_urls[0])) return response({ outcome: "source_used" });
    const write = await fetch(endpoint + "?on_conflict=id", { method: "POST",
      headers: { ...headers, Prefer: "resolution=ignore-duplicates,return=representation" },
      body: JSON.stringify(draft), signal: AbortSignal.timeout(8000),
    });
    if (!write.ok) return response({ error: "storage_write" }, 502);
    const records = await write.json();
    return response({ outcome: records.length ? "created" : "already_saved", id: draftId });
  } catch { return response({ error: "storage_error" }, 502); }
});
