#!/usr/bin/env python3
"""Validate the documentary project configuration."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "project.json"


def main() -> int:
    if not CONFIG_PATH.is_file():
        raise SystemExit("ERROR: config/project.json tidak ditemukan.")

    with CONFIG_PATH.open(encoding="utf-8") as file:
        config = json.load(file)

    video = config.get("video", {})
    sections = config.get("sections", [])

    required_video = ("title", "target_duration_seconds", "width", "height", "fps")
    missing = [key for key in required_video if key not in video]
    if missing:
        raise SystemExit(f"ERROR: pengaturan video belum lengkap: {', '.join(missing)}")

    if video["target_duration_seconds"] <= 0:
        raise SystemExit("ERROR: durasi video harus lebih dari nol.")
    if video["width"] <= 0 or video["height"] <= 0 or video["fps"] <= 0:
        raise SystemExit("ERROR: resolusi dan FPS harus lebih dari nol.")

    if not sections:
        raise SystemExit("ERROR: belum ada bagian cerita.")

    previous_end = 0
    for expected_number, section in enumerate(sections, start=1):
        if section.get("number") != expected_number:
            raise SystemExit("ERROR: nomor bagian cerita harus berurutan.")
        if not section.get("title"):
            raise SystemExit(f"ERROR: judul bagian {expected_number} kosong.")
        start, end = section.get("start"), section.get("end")
        if not isinstance(start, int) or not isinstance(end, int) or end <= start:
            raise SystemExit(f"ERROR: rentang waktu bagian {expected_number} tidak valid.")
        if start != previous_end:
            raise SystemExit(f"ERROR: ada celah atau tumpang tindih sebelum bagian {expected_number}.")
        previous_end = end

    if previous_end != video["target_duration_seconds"]:
        raise SystemExit("ERROR: total durasi bagian cerita tidak sama dengan target durasi video.")

    print("SUCCESS: konfigurasi proyek valid.")
    print(f"Judul: {video['title']}")
    print(f"Durasi target: {video['target_duration_seconds']} detik")
    print(f"Bagian cerita: {len(sections)}")
    print(f"Resolusi target: {video['width']}x{video['height']} @ {video['fps']} FPS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
