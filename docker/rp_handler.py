"""
RunPod Serverless worker handler for Blender 5.3 + Cycles OptiX slice rendering.
Installed at /opt/blender53/rp_handler.py inside the GHCR Docker image.
"""

from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import tempfile
import time

import runpod

BLENDER_BIN = os.environ.get("BLENDER_BIN", "/opt/blender53/blender")


def handler(job: dict) -> dict:
    t0 = time.time()
    inp = job.get("input", {})
    params = inp["params"]
    scripts = inp["scripts"]  # dict[filename -> utf-8 source]
    res = inp.get("res", "1920x1080")
    fps = int(inp.get("fps", 60))
    samples = int(inp.get("samples", 48))
    start_frame = int(inp.get("start_frame", 0))
    end_frame = int(inp.get("end_frame", 0))
    slice_idx = int(inp.get("slice_idx", 0))
    frame_count = end_frame - start_frame + 1

    workdir = tempfile.mkdtemp(prefix="rp_blender_")
    try:
        scripts_dir = os.path.join(workdir, "scripts")
        frames_dir = "/dev/shm/rp_frames" if os.path.isdir("/dev/shm") else os.path.join(workdir, "frames")
        if os.path.exists(frames_dir):
            shutil.rmtree(frames_dir, ignore_errors=True)
        os.makedirs(scripts_dir, exist_ok=True)
        os.makedirs(frames_dir, exist_ok=True)

        params_path = os.path.join(workdir, "params.json")
        with open(params_path, "w", encoding="utf-8") as f:
            json.dump(params, f)
        for fn, src in scripts.items():
            safe_name = os.path.basename(fn)
            with open(os.path.join(scripts_dir, safe_name), "w", encoding="utf-8") as f:
                f.write(src)

        cmd = [
            BLENDER_BIN, "--background",
            "--python", os.path.join(scripts_dir, "render_cli.py"), "--",
            "--engine", "cycles",
            "--params", params_path,
            "--res", res,
            "--fps", str(fps),
            "--samples", str(samples),
            "--fuzz-scale", "1.0",
            "--png-compression", "0",
            "--start-frame", str(start_frame),
            "--end-frame", str(end_frame),
            "--out-dir", frames_dir,
        ]
        subprocess.run(cmd, check=True)

        out_mp4 = os.path.join(workdir, f"part_{slice_idx}.mp4")
        enc_cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "warning", "-y",
            "-framerate", str(fps), "-start_number", str(start_frame),
            "-i", os.path.join(frames_dir, "frame_%04d.png"),
            "-frames:v", str(frame_count),
            "-c:v", "libx264", "-preset", "fast", "-crf", "15",
            "-g", "60", "-bf", "0", "-video_track_timescale", "60000",
            "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-movflags", "+faststart", out_mp4,
        ]
        subprocess.run(enc_cmd, check=True)

        with open(out_mp4, "rb") as f:
            mp4_b64 = base64.b64encode(f.read()).decode("ascii")

        return {
            "slice_idx": slice_idx,
            "start_frame": start_frame,
            "end_frame": end_frame,
            "frame_count": frame_count,
            "elapsed_sec": round(time.time() - t0, 2),
            "mp4_b64": mp4_b64,
        }
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
        if os.path.isdir("/dev/shm/rp_frames"):
            shutil.rmtree("/dev/shm/rp_frames", ignore_errors=True)


if __name__ == "__main__":
    runpod.serverless.start({"handler": handler})
