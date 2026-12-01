#!/usr/bin/env python3
"""Standalone scriptwriter worker for Outdoor Studio (KHUNG-style).
Free-first: Ollama on your Windows NVIDIA machine. No ChatGPT session, API key or fees.
Reads latest successful RSS metadata from the public Studio repository; generates original
Vietnamese script/storyboard; stores private results in Supabase. Does not approve/publish.
"""
import datetime as dt
import hashlib
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request
import uuid

BASE = "https://raw.githubusercontent.com/trung999g/outdoor-studio/main/data/hourly_research.json"
SUPA = os.getenv("SUPABASE_URL", "https://seuechmkcchugdatufus.supabase.co").rstrip("/")
OWNER = os.getenv("STUDIO_OWNER_ID", "").strip()
SERVICE = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
MODEL = os.getenv("SCRIPT_MODEL", "qwen3:8b")
INTERVAL_H = max(1, int(os.getenv("SCRIPT_MIN_HOURS", "1")))
LOG = pathlib.Path(os.getenv("STUDIO_WORK_DIR", str(pathlib.Path.home() / "OutdoorStudio"))) / "script_worker_status.json"


def record(stage, reason, **extra):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    data = {"worker": "scriptwriter-ollama", "stage": stage, "reason": reason,
            "at": dt.datetime.now(dt.timezone.utc).isoformat(), **extra}
    LOG.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(stage + " | " + reason, flush=True)


def request(url, method="GET", data=None, headers=None, timeout=90):
    payload = json.dumps(data, ensure_ascii=False).encode("utf-8") if data is not None else None
    req = urllib.request.Request(url, method=method, data=payload,
                                 headers={"Accept": "application/json",
                                          "Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read(8_000_000)
    return json.loads(raw.decode("utf-8")) if raw else []


def db(path, method="GET", data=None, return_rows=False):
    hdr = {"apikey": SERVICE, "Authorization": "Bearer " + SERVICE}
    if return_rows:
        hdr["Prefer"] = "return=representation"
    return request(SUPA + "/rest/v1/" + path, method, data, hdr)


def load_signal():
    snapshot = request(BASE + "?v=" + str(int(dt.datetime.now().timestamp())))
    when = dt.datetime.fromisoformat(snapshot["collected_at"].replace("Z", "+00:00"))
    if (dt.datetime.now(dt.timezone.utc) - when).total_seconds() > 48 * 3600:
        raise ValueError("RSS snapshot older than 48 hours")
    items = snapshot.get("items", [])
    if not items:
        raise ValueError("Research file contains no RSS signals")
    return snapshot


def validate(idea):
    if not isinstance(idea, dict) or not isinstance(idea.get("title"), str) or not isinstance(idea.get("script"), str):
        raise ValueError("Model response lacks title or script")
    if len(idea["script"].strip()) < 150:
        raise ValueError("Generated script too short")
    shots = idea.get("storyboard")
    if not isinstance(shots, list) or not 8 <= len(shots) <= 14:
        raise ValueError("Storyboard must contain 8-14 shots")
    seen = set()
    previous = None
    for i, shot in enumerate(shots):
        if not isinstance(shot, dict):
            raise ValueError("Invalid storyboard shot")
        for prop in ("story_beat_id", "shot_id", "action", "camera", "state_before",
                     "state_after", "visual_prompt", "sound_prompt"):
            if not isinstance(shot.get(prop), str) or not shot[prop].strip():
                raise ValueError("Storyboard shot missing " + prop)
        if shot["shot_id"] in seen:
            raise ValueError("Duplicate shot identifier")
        seen.add(shot["shot_id"])
        sec = shot.get("seconds")
        if not isinstance(sec, (int, float)) or not 3 <= sec <= 12:
            raise ValueError("Invalid shot duration")
        if previous is not None and shot["state_before"] != previous:
            raise ValueError("Shot continuity broken at " + str(i))
        previous = shot["state_after"]
    return idea


def ollama_generate(snapshot):
    signals = [{"title": x.get("title", ""), "source": x.get("source_name", ""),
                "url": x.get("source_url", "")} for x in snapshot["items"][:8]]
    prompt = json.dumps({
        "task": "Write an ORIGINAL Vietnamese Outdoor Cooking ASMR short-video concept. "
                "The RSS headlines are inspiration ONLY, not actual footage observations. "
                "Do not copy videos or claim to have watched them. No invented facts. "
                "Output only JSON with title, script, storyboard and production_notes. "
                "Script must have strong first-three-second visual hook, coherent recipe actions, "
                "continuity state between shots, food safety and safe fire cleanup. "
                "8 to 14 shots; seconds per shot 3 to 12. "
                "Use 9:16 cinematic prompts in English for visual_prompt and sound_prompt. "
                "Each storyboard object MUST have story_beat_id, shot_id, seconds, "
                "action, camera, state_before, state_after, visual_prompt, sound_prompt. "
                "Each state_before MUST equal the previous shot's state_after exactly. "
                "Production_notes should include suggested narration text or an empty "
                "narration string when ASMR-only, plus character/prop/environment bible.",
        "niche": snapshot["niche"], "source_signals": signals}, ensure_ascii=False)
    result = request(OLLAMA_URL + "/api/generate", "POST",
                     {"model": MODEL, "prompt": prompt, "stream": False, "format": "json",
                      "options": {"temperature": 0.45, "num_ctx": 8192, "num_predict": 4600}},
                     timeout=900)
    raw = result.get("response", "")
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("Ollama returned empty response")
    return validate(json.loads(raw))


def main():
    if not SERVICE or not OWNER:
        record("blocked", "Configure STUDIO_OWNER_ID and SUPABASE_SERVICE_ROLE_KEY as private Windows user environment variables")
        return 2
    try:
        uuid.UUID(OWNER)
        snapshot = load_signal()
        sha = hashlib.sha256(json.dumps(
            [x.get("source_url", "") for x in snapshot["items"][:8]], sort_keys=True
        ).encode()).hexdigest()
        prior = db("creative_briefs?select=id,created_at,production_notes&owner_id=eq." + OWNER +
                   "&order=created_at.desc&limit=8")
        now = dt.datetime.now(dt.timezone.utc)
        for prev in prior:
            notes = prev.get("production_notes") or {}
            if notes.get("source_signature") == sha:
                record("skipped", "Already generated a script for this exact research snapshot")
                return 0
            created = dt.datetime.fromisoformat(prev["created_at"].replace("Z", "+00:00"))
            if (now - created).total_seconds() < INTERVAL_H * 3600:
                record("skipped", "Rate limit: next script can be generated after configured interval")
                return 0
        record("running", "Generating original script using local " + MODEL)
        run_rows = db("agent_runs", "POST",
                      {"owner_id": OWNER, "agent_key": "script", "status": "running",
                       "attempts": 1, "input": {"niche": snapshot["niche"],
                                                "research_collected_at": snapshot["collected_at"],
                                                "model": "ollama/" + MODEL}}, True)
        run_id = run_rows[0]["id"]
        try:
            draft = ollama_generate(snapshot)
            notes = draft.get("production_notes") if isinstance(draft.get("production_notes"), dict) else {}
            notes.update({"source_signature": sha,
                          "evidence_level": "rss_metadata_only", "source_run": snapshot["collected_at"],
                          "generated_by": "standalone-ollama-scriptwriter"})
            saved = db("creative_briefs", "POST",
                       {"owner_id": OWNER, "niche": snapshot["niche"],
                        "source_urls": [x.get("source_url") for x in snapshot["items"][:8]],
                        "title": draft["title"][:200], "script": draft["script"][:15000],
                        "storyboard": draft["storyboard"], "production_notes": notes,
                        "model": "ollama/" + MODEL, "status": "draft"}, True)
            db("agent_runs?id=eq." + run_id, "PATCH",
               {"status": "completed", "output": {"creative_brief_id": saved[0]["id"],
                                                 "shot_count": len(draft["storyboard"])}})
            record("completed", "New script and storyboard available in Creative Library",
                   brief_id=saved[0]["id"], shot_count=len(draft["storyboard"]))
        except Exception:
            db("agent_runs?id=eq." + run_id, "PATCH",
               {"status": "failed", "error_message": "Local model or validation failed"})
            raise
    except (urllib.error.URLError, ValueError, KeyError, IndexError, TypeError, json.JSONDecodeError) as ex:
        record("failed", type(ex).__name__ + ": " + str(ex)[:240])
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
