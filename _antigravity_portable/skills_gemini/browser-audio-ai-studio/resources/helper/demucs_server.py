#!/usr/bin/env python3
"""
Browser Audio AI Studio - Local Static & PyTorch HTDemucs v4 Server
Serves a static web directory and exposes multi-threaded neural 4-stem separation:
  - GET  /api/stems/capabilities
  - POST /api/stems/separate          (raw 16-bit PCM WAV body)
  - GET  /api/stems/status/<job_id>
  - GET  /api/stems/download/<job_id>/<vocals|drums|bass|other>
"""

import argparse
import io
import json
import os
import threading
import time
import urllib.parse
import uuid as uuid_lib
import wave
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

_DEMUCS_LOCK = threading.Lock()
_DEMUCS_MODEL = None
_DEMUCS_DEVICE = "cpu"
_STEM_JOBS = {}


def check_demucs_available() -> dict:
    try:
        import numpy  # noqa: F401
        import scipy  # noqa: F401
        import torch
        import demucs.pretrained  # noqa: F401

        device = "cuda" if torch.cuda.is_available() else "cpu"
        return {
            "available": True,
            "engine": "htdemucs-v4",
            "device": device,
            "stems": ["vocals", "drums", "bass", "other"],
        }
    except Exception as exc:
        return {
            "available": False,
            "engine": "none",
            "device": "none",
            "error": str(exc),
        }


def get_demucs_model():
    global _DEMUCS_MODEL, _DEMUCS_DEVICE
    with _DEMUCS_LOCK:
        if _DEMUCS_MODEL is None:
            import torch
            from demucs.pretrained import get_model

            _DEMUCS_DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
            model = get_model("htdemucs")
            model.eval()
            model.to(_DEMUCS_DEVICE)
            _DEMUCS_MODEL = model
        return _DEMUCS_MODEL, _DEMUCS_DEVICE


def decode_wav_bytes_to_stereo_float32(wav_bytes: bytes):
    import numpy as np

    with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
        n_channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        framerate = wf.getframerate()
        n_frames = wf.getnframes()
        raw_pcm = wf.readframes(n_frames)

    if sampwidth == 2:
        samples = np.frombuffer(raw_pcm, dtype=np.int16).astype(np.float32) / 32768.0
    elif sampwidth == 4:
        samples = np.frombuffer(raw_pcm, dtype=np.int32).astype(np.float32) / 2147483648.0
    elif sampwidth == 1:
        samples = (np.frombuffer(raw_pcm, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
    else:
        raise ValueError(f"Unsupported WAV sample width: {sampwidth} bytes")

    samples = samples.reshape(-1, n_channels)
    if n_channels == 1:
        stereo = np.stack([samples[:, 0], samples[:, 0]], axis=0)
    else:
        stereo = np.stack([samples[:, 0], samples[:, 1]], axis=0)
    return framerate, stereo


def encode_stereo_float32_to_wav_bytes(stereo_arr, sample_rate: int = 44100) -> bytes:
    import numpy as np

    clipped = np.clip(stereo_arr, -1.0, 1.0)
    interleaved = np.empty((clipped.shape[1] * 2,), dtype=np.int16)
    interleaved[0::2] = (clipped[0] * 32767.0).astype(np.int16)
    interleaved[1::2] = (clipped[1] * 32767.0).astype(np.int16)

    out_io = io.BytesIO()
    with wave.open(out_io, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(interleaved.tobytes())
    return out_io.getvalue()


def _prune_old_jobs(max_jobs: int = 3):
    now = time.time()
    expired = [jid for jid, j in list(_STEM_JOBS.items()) if now - j["created_at"] > 1800]
    for jid in expired:
        _STEM_JOBS.pop(jid, None)
    while len(_STEM_JOBS) > max_jobs:
        oldest = min(_STEM_JOBS.keys(), key=lambda k: _STEM_JOBS[k]["created_at"])
        _STEM_JOBS.pop(oldest, None)


def _run_demucs_job(job_id: str, wav_bytes: bytes):
    job = _STEM_JOBS.get(job_id)
    if not job:
        return

    try:
        import numpy as np
        import torch
        from demucs.apply import apply_model
        from scipy import signal

        job["stage"] = "Loading Meta HTDemucs v4 neural network..."
        job["progress"] = 4
        model, device = get_demucs_model()
        target_sr = int(getattr(model, "samplerate", 44100))

        job["stage"] = "Decoding & standardizing stereo waveform..."
        job["progress"] = 8
        sr, audio_np = decode_wav_bytes_to_stereo_float32(wav_bytes)

        if sr != target_sr:
            num_target = max(1, int(round(audio_np.shape[1] * target_sr / float(sr))))
            audio_np = signal.resample(audio_np, num_target, axis=1).astype(np.float32)

        total_samples = max(1, audio_np.shape[1])
        seg_samples = int(7.8 * target_sr)

        wav_tensor = torch.from_numpy(audio_np).to(device)
        ref = wav_tensor.mean(0)
        ref_mean = ref.mean()
        ref_std = ref.std() + 1e-8
        wav_norm = (wav_tensor - ref_mean) / ref_std

        job["stage"] = f"Separating 4 neural stems on {device.upper()}..."
        job["progress"] = 12

        def on_progress(info: dict):
            offset = int(info.get("segment_offset", 0))
            state = info.get("state", "start")
            done_samples = offset + (seg_samples if state == "end" else int(seg_samples * 0.35))
            ratio = min(1.0, max(0.0, done_samples / float(total_samples)))
            pct = min(94, 12 + int(ratio * 82))
            if pct > job["progress"]:
                job["progress"] = pct
                sec_done = min(total_samples, done_samples) / float(target_sr)
                sec_tot = total_samples / float(target_sr)
                job["stage"] = f"HTDemucs neural pass: {sec_done:.0f}s / {sec_tot:.0f}s ({pct}%)"

        with torch.no_grad():
            out_sources = apply_model(
                model,
                wav_norm[None],
                shifts=0,
                split=True,
                overlap=0.25,
                progress=False,
                device=device,
                callback=on_progress,
            )[0]
            out_sources = out_sources * ref_std + ref_mean

        job["stage"] = "Encoding isolated 16-bit studio WAV stems..."
        job["progress"] = 96

        source_names = list(getattr(model, "sources", ["drums", "bass", "other", "vocals"]))
        out_np = out_sources.detach().cpu().numpy()
        job["stems"] = {
            name: encode_stereo_float32_to_wav_bytes(out_np[idx], target_sr)
            for idx, name in enumerate(source_names)
        }
        job["progress"] = 100
        job["stage"] = "4-Stem Neural Separation Complete!"
        job["status"] = "done"
    except Exception as exc:
        job["status"] = "error"
        job["error"] = str(exc)
        job["stage"] = f"Stem separation error: {exc}"


class StudioServerHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Song-Id")
        self.send_header("Cache-Control", "no-cache, must-revalidate")
        super().end_headers()

    def _send_json(self, status_code: int, payload: dict):
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path

        if path == "/api/stems/capabilities":
            self._send_json(200, check_demucs_available())
            return

        if path.startswith("/api/stems/status/"):
            job_id = path.split("/api/stems/status/", 1)[1].strip("/")
            job = _STEM_JOBS.get(job_id)
            if not job:
                self._send_json(404, {"error": "Job not found"})
                return
            self._send_json(
                200,
                {
                    "job_id": job_id,
                    "status": job["status"],
                    "progress": job["progress"],
                    "stage": job["stage"],
                    "error": job["error"],
                    "stems": list(job["stems"].keys()) if job["stems"] else [],
                },
            )
            return

        if path.startswith("/api/stems/download/"):
            parts = path.split("/api/stems/download/", 1)[1].strip("/").split("/")
            if len(parts) == 2:
                job_id, stem_name = parts[0], parts[1].lower()
                job = _STEM_JOBS.get(job_id)
                if job and job.get("stems") and stem_name in job["stems"]:
                    wav_data = job["stems"][stem_name]
                    self.send_response(200)
                    self.send_header("Content-Type", "audio/wav")
                    self.send_header("Content-Length", str(len(wav_data)))
                    self.end_headers()
                    self.wfile.write(wav_data)
                    return
            self._send_json(404, {"error": "Stem audio not found"})
            return

        super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/stems/separate"):
            caps = check_demucs_available()
            if not caps.get("available"):
                self._send_json(503, {"error": f"Local HTDemucs unavailable: {caps.get('error')}"})
                return
            length = int(self.headers.get("Content-Length", 0))
            if length <= 0:
                self._send_json(400, {"error": "Empty audio payload"})
                return
            wav_bytes = self.rfile.read(length)
            _prune_old_jobs(max_jobs=3)
            job_id = uuid_lib.uuid4().hex[:12]
            _STEM_JOBS[job_id] = {
                "status": "processing",
                "progress": 1,
                "stage": "Queued for HTDemucs v4 neural separation...",
                "stems": None,
                "error": None,
                "created_at": time.time(),
            }
            threading.Thread(target=_run_demucs_job, args=(job_id, wav_bytes), daemon=True).start()
            self._send_json(202, {"job_id": job_id, "status": "processing"})
            return

        self.send_response(404)
        self.end_headers()


def main():
    parser = argparse.ArgumentParser(description="Browser Audio AI Studio Local HTDemucs Server")
    parser.add_argument("--port", type=int, default=8899, help="HTTP port (default: 8899)")
    parser.add_argument("--dir", default=".", help="Static web root directory")
    args = parser.parse_args()

    handler = lambda *a, **kw: StudioServerHandler(*a, directory=args.dir, **kw)
    httpd = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    caps = check_demucs_available()
    print(f"[*] Studio Server: http://127.0.0.1:{args.port} (root: {os.path.abspath(args.dir)})")
    print(f"[*] HTDemucs v4:   {'READY (' + caps['device'].upper() + ')' if caps['available'] else 'UNAVAILABLE'}")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
