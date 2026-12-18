#!/usr/bin/env python3
"""Batch CSV-to-MP4 generator for Meta Muse Video 2.0 (muse-video-2) via ClipRelay AI."""
import argparse
import csv
import os
import time
from pathlib import Path
from urllib.parse import quote, urljoin
import requests

API_BASE = "https://cliprelayai.com"
RATE_PER_SEC = 0.018


def load_shots(csv_path: Path):
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def submit_video(api_key: str, row: dict) -> str:
    payload = {
        "model": "muse-video-2",
        "prompt": row["prompt"].strip(),
        "aspect_ratio": (row.get("aspect_ratio") or "9:16").strip(),
        "resolution": "720p",
        "duration": int(row.get("duration") or 6),
    }
    refs = [u.strip() for u in (row.get("image_urls") or "").split("|") if u.strip()]
    if refs:
        payload["image_urls"] = refs[:10]

    resp = requests.post(
        f"{API_BASE}/v1/video/generations",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=payload,
        timeout=30,
    )
    resp.raise_for_status()
    body = resp.json()
    task_id = body.get("task_id") or body.get("id") or (body.get("data") or {}).get("task_id")
    if not task_id:
        raise RuntimeError("No task ID in response. Check your task history before resubmitting.")
    return str(task_id)


def poll_task(api_key: str, task_id: str, interval: int = 5) -> str:
    headers = {"Authorization": f"Bearer {api_key}"}
    while True:
        resp = requests.get(f"{API_BASE}/v1/tasks/{quote(task_id, safe='')}", headers=headers, timeout=30)
        resp.raise_for_status()
        body = resp.json()
        data = body if body.get("status") else body.get("data", {})
        status = data.get("status")
        if status in ("completed", "succeeded"):
            url = data.get("video_url") or data.get("url") or data.get("result_url")
            if not url:
                videos = (data.get("result") or {}).get("videos") or []
                url = videos[0].get("url") if videos else None
            if isinstance(url, list):
                url = next(iter(url), None)
            if not url:
                raise RuntimeError(f"Task {task_id} completed without a download URL.")
            return urljoin(API_BASE, url)
        if status in ("failed", "cancelled", "canceled", "error"):
            raise RuntimeError(f"Task {task_id} ended with status {status}.")
        if not status:
            raise RuntimeError(f"Missing status for task {task_id}.")
        time.sleep(interval)


def main():
    parser = argparse.ArgumentParser(description="Batch render Meta Muse Video 2.0 clips from CSV.")
    parser.add_argument("--csv", default="shots.csv", help="Input CSV file")
    parser.add_argument("--out", default="outputs", help="Output directory")
    parser.add_argument("--dry-run", action="store_true", help="Estimate batch cost without calling API")
    args = parser.parse_args()

    shots = load_shots(Path(args.csv))
    total_sec = sum(int(r.get("duration") or 6) for r in shots)
    print(f"Loaded {len(shots)} shots | Total duration: {total_sec}s | Est. cost: ${total_sec * RATE_PER_SEC:.3f} ($0.018/s)")
    if args.dry_run:
        return

    api_key = os.environ.get("CLIPRELAY_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Missing CLIPRELAY_API_KEY environment variable.")

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    for idx, row in enumerate(shots, start=1):
        name = row.get("id") or f"shot_{idx:03d}"
        if "/" in name or "\\" in name or ":" in name or name in (".", ".."):
            raise ValueError(f"Invalid shot ID on row {idx}")
        task_id = submit_video(api_key, row)
        print(f"[{name}] Queued task_id={task_id}")
        video_url = poll_task(api_key, task_id)
        mp4 = requests.get(video_url, timeout=120)
        mp4.raise_for_status()
        dest = out_dir / f"{name}.mp4"
        dest.write_bytes(mp4.content)
        print(f"[{name}] Saved -> {dest}")


if __name__ == "__main__":
    main()
