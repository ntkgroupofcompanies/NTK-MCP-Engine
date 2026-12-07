#!/usr/bin/env python3
"""Multi-command CLI helper for the browser-audio-ai-studio skill.

Subcommands:
  - check-env:    Probe Python/PyTorch/Demucs/FFmpeg availability & Hugging Face ONNX reachability.
  - fetch-libs:   Vendor pinned browser encoder/archive libraries (lame.all.js, jszip.min.js).
  - scaffold:     Copy verified modular ES audio/AI/video/vault engines into a project.
  - audit-static: Audit ES module graph, Mid/Side DSP regressions, PWA manifest, and sync deploy folder.

All subcommands write structured JSON output to --output and keep stdout concise.
"""

# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib import error as urllib_error
from urllib import request as urllib_request

SKILL_ROOT = Path(__file__).resolve().parent.parent
RESOURCES_DIR = SKILL_ROOT / "resources"
MODULES_SRC_DIR = RESOURCES_DIR / "modules"
HELPER_SRC_FILE = RESOURCES_DIR / "helper" / "demucs_server.py"

ONNX_MODEL_URL = "https://huggingface.co/timcsy/demucs-web-onnx/resolve/main/htdemucs_embedded.onnx"

VENDORED_LIBS = {
    "lamejs": {
        "filename": "lame.all.js",
        "url": "https://cdn.jsdelivr.net/npm/lamejs@1.2.1/lame.all.js",
        "min_bytes": 400_000,
    },
    "jszip": {
        "filename": "jszip.min.js",
        "url": "https://cdn.jsdelivr.net/npm/jszip@3.10.1/dist/jszip.min.js",
        "min_bytes": 80_000,
    },
}

MODULE_GROUPS = {
    "core": ["audio-converter.js", "mp3-encoder.js"],
    "stems": ["audio-converter.js", "vault-db.js", "stem-engine.js", "stem-mixer.js"],
    "fx": ["audio-converter.js", "audio-fx.js"],
    "id3": ["id3-writer.js"],
    "lyrics": ["lyrics-utils.js"],
    "zip": ["audio-converter.js", "mp3-encoder.js", "id3-writer.js", "lyrics-utils.js", "zip-packager.js"],
    "video": ["audio-converter.js", "lyrics-utils.js", "video-generator.js"],
    "vault": ["vault-db.js"],
}


class RateLimitError(Exception):
    """Raised when an external CDN or model host returns HTTP 429 after retries."""


class CrossProcessRateLimiter:
    """File-lock-backed rate limiter shared across concurrent subagents on the machine."""

    REQUESTS_PER_SECOND = 1.0

    def __init__(self, qps: float = 1.0):
        self.qps = max(0.1, float(qps))
        self.delay = 1.0 / self.qps
        self._last_mono = 0.0
        self._lock_path = Path(tempfile.gettempdir()) / "browser_audio_ai_studio_ratelimit.lock"

    def wait(self) -> None:
        # Local in-process monotonic guard
        elapsed_local = time.monotonic() - self._last_mono
        if elapsed_local < self.delay:
            time.sleep(self.delay - elapsed_local)

        # Cross-process file lock guard
        self._lock_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._lock_path, "a+b") as lf:
            self._acquire(lf)
            try:
                lf.seek(0)
                raw = lf.read().decode("utf-8", errors="ignore").strip()
                now_wall = time.time()
                if raw:
                    try:
                        last_wall = float(raw)
                        wait_sec = self.delay - (now_wall - last_wall)
                        if 0 < wait_sec <= 10.0:
                            time.sleep(wait_sec)
                    except ValueError:
                        pass
                lf.seek(0)
                lf.truncate()
                lf.write(f"{time.time():.6f}".encode("utf-8"))
                lf.flush()
            finally:
                self._release(lf)

        self._last_mono = time.monotonic()

    @staticmethod
    def _acquire(file_obj) -> None:
        if os.name == "nt":
            import msvcrt

            file_obj.seek(0)
            for _ in range(50):
                try:
                    msvcrt.locking(file_obj.fileno(), msvcrt.LK_NBLCK, 1)
                    return
                except OSError:
                    time.sleep(0.05)
        else:
            import fcntl

            fcntl.flock(file_obj.fileno(), fcntl.LOCK_EX)

    @staticmethod
    def _release(file_obj) -> None:
        if os.name == "nt":
            import msvcrt

            try:
                file_obj.seek(0)
                msvcrt.locking(file_obj.fileno(), msvcrt.LK_UNLCK, 1)
            except OSError:
                pass
        else:
            import fcntl

            try:
                fcntl.flock(file_obj.fileno(), fcntl.LOCK_UN)
            except OSError:
                pass


class PoliteHttpFetcher:
    """Stdlib HTTP client enforcing 1 req/s rate limit, 429/5xx retries, and body error reporting."""

    REQUESTS_PER_SECOND = 1.0

    def __init__(self):
        self.limiter = CrossProcessRateLimiter(qps=self.REQUESTS_PER_SECOND)

    def fetch_bytes(self, url: str, method: str = "GET", retries: int = 3, timeout: float = 30.0) -> tuple[int, dict, bytes]:
        for attempt in range(retries):
            self.limiter.wait()
            try:
                req = urllib_request.Request(
                    url,
                    method=method,
                    headers={"User-Agent": "browser-audio-ai-studio-cli/1.0"},
                )
                with urllib_request.urlopen(req, timeout=timeout) as resp:
                    headers = {k.lower(): v for k, v in resp.headers.items()}
                    body = b"" if method == "HEAD" else resp.read()
                    return resp.status, headers, body
            except urllib_error.HTTPError as exc:
                if exc.code == 429:
                    wait = 2**attempt
                    print(
                        f"Rate limited (429) on {url}, retrying in {wait}s (attempt {attempt + 1}/{retries})...",
                        file=sys.stderr,
                    )
                    if attempt == retries - 1:
                        raise RateLimitError(
                            f"HTTP 429 Too Many Requests from {url}. "
                            f"Rate limit ({self.REQUESTS_PER_SECOND} req/s) exceeded after {retries} retries."
                        ) from exc
                    time.sleep(wait)
                    continue
                if exc.code >= 500:
                    wait = 2**attempt
                    print(
                        f"Server error {exc.code} on {url}, retrying in {wait}s (attempt {attempt + 1}/{retries})...",
                        file=sys.stderr,
                    )
                    if attempt == retries - 1:
                        raise RuntimeError(f"Server error HTTP {exc.code} from {url} after {retries} retries.") from exc
                    time.sleep(wait)
                    continue
                try:
                    err_body = exc.read().decode("utf-8", errors="replace")[:1000]
                except OSError:
                    err_body = str(exc.reason)
                raise RuntimeError(f"HTTP {exc.code} from {url}: {err_body}") from exc
            except urllib_error.URLError as exc:
                if attempt == retries - 1:
                    raise RuntimeError(f"Failed to connect to {url} after {retries} attempts: {exc}") from exc
                time.sleep(2**attempt)
        raise RuntimeError(f"Exhausted retries for {url}")


def write_output(data: dict, output_file: str) -> None:
    out_path = Path(output_file)
    try:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        print(f"Success! Data written to: {out_path}")
    except (OSError, TypeError) as exc:
        print(f"Error writing output file {out_path}: {exc}", file=sys.stderr)
        sys.exit(1)


def _discover_python_candidates() -> list[str]:
    candidates = []
    # 1. Check workspace .venv / venv first
    cwd = Path.cwd()
    for venv_name in (".venv", "venv"):
        win_py = cwd / venv_name / "Scripts" / "python.exe"
        nix_py = cwd / venv_name / "bin" / "python"
        if win_py.exists():
            candidates.append(str(win_py))
        if nix_py.exists():
            candidates.append(str(nix_py))

    # 2. Check active VIRTUAL_ENV unless it is uv's ephemeral PEP 723 script cache
    env_venv = os.environ.get("VIRTUAL_ENV")
    if env_venv and "environments-v2" not in env_venv:
        for rel in ("Scripts/python.exe", "bin/python"):
            p = Path(env_venv) / rel
            if p.exists():
                candidates.append(str(p))

    # 3. Scan all PATH directories so uv's ephemeral script venv doesn't shadow host Python
    exe_names = ("python.exe", "python3.exe") if os.name == "nt" else ("python3", "python")
    for path_dir in os.environ.get("PATH", "").split(os.pathsep):
        if not path_dir or "environments-v2" in path_dir:
            continue
        p_dir = Path(path_dir)
        for exe in exe_names:
            candidate = p_dir / exe
            if candidate.is_file() and "WindowsApps" not in str(candidate):
                candidates.append(str(candidate))

    candidates.append(sys.executable)

    seen = set()
    unique = []
    for c in candidates:
        norm = os.path.normcase(os.path.abspath(c))
        if norm not in seen:
            seen.add(norm)
            unique.append(c)
    return unique


def cmd_check_env(args: argparse.Namespace) -> dict:
    probe_code = (
        "import json\n"
        "res = {'torch': False, 'demucs': False, 'scipy': False, 'numpy': False, 'device': 'none', 'torch_version': None}\n"
        "try:\n"
        "    import numpy; res['numpy'] = True\n"
        "except Exception: pass\n"
        "try:\n"
        "    import scipy; res['scipy'] = True\n"
        "except Exception: pass\n"
        "try:\n"
        "    import torch\n"
        "    res['torch'] = True\n"
        "    res['torch_version'] = torch.__version__\n"
        "    res['device'] = 'cuda' if torch.cuda.is_available() else 'cpu'\n"
        "except Exception: pass\n"
        "try:\n"
        "    import demucs.pretrained; res['demucs'] = True\n"
        "except Exception: pass\n"
        "print(json.dumps(res))\n"
    )

    best_env = {
        "python_executable": None,
        "torch": False,
        "demucs": False,
        "scipy": False,
        "numpy": False,
        "device": "none",
        "torch_version": None,
    }

    for py_bin in _discover_python_candidates():
        try:
            proc = subprocess.run(
                [py_bin, "-c", probe_code],
                capture_output=True,
                text=True,
                timeout=12,
                check=False,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                parsed = json.loads(proc.stdout.strip().splitlines()[-1])
                parsed["python_executable"] = py_bin
                if parsed.get("torch") and parsed.get("demucs"):
                    best_env = parsed
                    break
                if best_env["python_executable"] is None:
                    best_env = parsed
        except Exception:
            continue

    ffmpeg_path = shutil.which("ffmpeg")
    tier1_ready = bool(best_env["torch"] and best_env["demucs"] and best_env["scipy"] and best_env["numpy"])

    onnx_probe = {"reachable": False, "url": ONNX_MODEL_URL, "http_status": None, "cors": None}
    if not args.skip_network:
        fetcher = PoliteHttpFetcher()
        try:
            status, headers, _ = fetcher.fetch_bytes(ONNX_MODEL_URL, method="HEAD", retries=2, timeout=12.0)
            onnx_probe["reachable"] = status in (200, 302)
            onnx_probe["http_status"] = status
            onnx_probe["cors"] = headers.get("access-control-allow-origin")
        except Exception as exc:
            onnx_probe["error"] = str(exc)

    return {
        "tier1_local_pytorch_htdemucs": {
            "status": "PASS" if tier1_ready else "MISSING",
            "ready": tier1_ready,
            **best_env,
        },
        "tier2_browser_onnx_htdemucs": {
            "status": "PASS" if (onnx_probe["reachable"] or args.skip_network) else "PARTIAL",
            **onnx_probe,
        },
        "ffmpeg": {
            "available": bool(ffmpeg_path),
            "path": ffmpeg_path,
        },
        "recommended_mode": "auto-hybrid" if tier1_ready else "browser-webgpu-wasm-onnx",
    }


def cmd_fetch_libs(args: argparse.Namespace) -> dict:
    target_dir = Path(args.target_dir).resolve()
    lib_dir = target_dir / "lib"
    lib_dir.mkdir(parents=True, exist_ok=True)

    requested = [x.strip().lower() for x in args.libs.split(",") if x.strip()]
    if "all" in requested:
        selected_keys = list(VENDORED_LIBS.keys())
    else:
        unknown = [k for k in requested if k not in VENDORED_LIBS]
        if unknown:
            raise ValueError(f"Unknown library key(s): {unknown}. Valid choices: {list(VENDORED_LIBS.keys())} or 'all'.")
        selected_keys = requested

    fetcher = PoliteHttpFetcher()
    downloaded = []

    for key in selected_keys:
        meta = VENDORED_LIBS[key]
        dest_file = lib_dir / meta["filename"]
        status, _, body = fetcher.fetch_bytes(meta["url"], method="GET", retries=3, timeout=30.0)
        if len(body) < meta["min_bytes"]:
            raise RuntimeError(
                f"Downloaded {meta['filename']} from {meta['url']} is unexpectedly truncated ({len(body)} bytes)."
            )
        dest_file.write_bytes(body)
        sha256 = hashlib.sha256(body).hexdigest()
        downloaded.append(
            {
                "library": key,
                "filename": meta["filename"],
                "path": str(dest_file),
                "bytes": len(body),
                "sha256": sha256,
                "http_status": status,
                "status": "PASS",
            }
        )

    return {
        "target_lib_dir": str(lib_dir),
        "downloaded_count": len(downloaded),
        "libraries": downloaded,
    }


def cmd_scaffold(args: argparse.Namespace) -> dict:
    base_dir = Path(args.target_dir).resolve()
    if args.layout == "three-folder":
        (base_dir / "files").mkdir(parents=True, exist_ok=True)
        (base_dir / "working").mkdir(parents=True, exist_ok=True)
        (base_dir / "completed").mkdir(parents=True, exist_ok=True)
        web_root = base_dir / "working"
    else:
        base_dir.mkdir(parents=True, exist_ok=True)
        web_root = base_dir

    raw_mods = [m.strip().lower() for m in args.modules.split(",") if m.strip()]
    include_all = "all" in raw_mods

    js_files_to_copy: set[str] = set()
    include_demucs_web = False
    include_local_server = False

    if include_all:
        for group_files in MODULE_GROUPS.values():
            js_files_to_copy.update(group_files)
        include_demucs_web = True
        include_local_server = True
    else:
        for token in raw_mods:
            if token == "local-server":
                include_local_server = True
            elif token in MODULE_GROUPS:
                js_files_to_copy.update(MODULE_GROUPS[token])
                if token == "stems":
                    include_demucs_web = True
            else:
                raise ValueError(
                    f"Unknown module group '{token}'. Valid options: {sorted(list(MODULE_GROUPS.keys()) + ['local-server', 'all'])}"
                )

    js_dest = web_root / "js"
    js_dest.mkdir(parents=True, exist_ok=True)

    copied_files = []
    for fname in sorted(js_files_to_copy):
        src = MODULES_SRC_DIR / fname
        dst = js_dest / fname
        if not src.exists():
            raise FileNotFoundError(f"Missing skill resource module: {src}")
        shutil.copy2(src, dst)
        copied_files.append(str(dst))

    if include_demucs_web:
        demucs_src = MODULES_SRC_DIR / "demucs-web"
        demucs_dst = web_root / "lib" / "demucs-web"
        demucs_dst.mkdir(parents=True, exist_ok=True)
        for item in sorted(demucs_src.glob("*.js")):
            target_item = demucs_dst / item.name
            shutil.copy2(item, target_item)
            copied_files.append(str(target_item))

    if include_local_server:
        helper_dst = web_root / "helper" / "demucs_server.py"
        helper_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(HELPER_SRC_FILE, helper_dst)
        copied_files.append(str(helper_dst))

    return {
        "layout": args.layout,
        "workspace_dir": str(base_dir),
        "web_root": str(web_root),
        "copied_count": len(copied_files),
        "copied_files": copied_files,
        "status": "PASS",
    }


def _mirror_tree(src: Path, dst: Path) -> int:
    ignore_names = {"__pycache__", ".git", ".venv", "venv", "node_modules"}
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True, exist_ok=True)
    copied = 0
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in ignore_names]
        rel = Path(root).relative_to(src)
        target_root = dst / rel
        target_root.mkdir(parents=True, exist_ok=True)
        for f in files:
            if f.endswith(".pyc"):
                continue
            shutil.copy2(Path(root) / f, target_root / f)
            copied += 1
    return copied


def cmd_audit_static(args: argparse.Namespace) -> dict:
    src_dir = Path(args.source_dir).resolve()
    if not src_dir.exists():
        raise FileNotFoundError(f"Source directory does not exist: {src_dir}")

    checks = []
    has_failure = False

    # 1. Check for prohibited fake Mid/Side (L+R)*0.5 stem formulas
    mid_side_regex = re.compile(r"\(\s*(?:l|left|leftIn)\s*\+\s*(?:r|right|rightIn)\s*\)\s*\*\s*0\.5", re.IGNORECASE)
    offending_mid_side = []
    for js_file in src_dir.rglob("*.js"):
        if "lame.all.js" in js_file.name or "jszip.min.js" in js_file.name:
            continue
        text = js_file.read_text(encoding="utf-8", errors="ignore")
        if mid_side_regex.search(text):
            offending_mid_side.append(str(js_file.relative_to(src_dir)))

    if offending_mid_side:
        has_failure = True
        checks.append(
            {
                "check": "no_fake_mid_side_stems",
                "status": "FAIL",
                "details": f"Prohibited Mid/Side (L+R)*0.5 stem code detected in: {offending_mid_side}",
            }
        )
    else:
        checks.append(
            {
                "check": "no_fake_mid_side_stems",
                "status": "PASS",
                "details": "Zero naive Mid/Side vocal-cancellation formulas detected.",
            }
        )

    # 2. Check ES module relative import consistency & file existence
    import_regex = re.compile(r"""from\s+['"](\.\.?/[^'"]+\.js)(\?[^'"]*)?['"]""")
    missing_imports = []
    query_variants: dict[str, set[str]] = {}

    for js_file in src_dir.rglob("*.js"):
        if js_file.name in ("lame.all.js", "jszip.min.js", "sw.js"):
            continue
        text = js_file.read_text(encoding="utf-8", errors="ignore")
        for match in import_regex.finditer(text):
            rel_spec, query_tag = match.group(1), match.group(2) or ""
            resolved = (js_file.parent / rel_spec).resolve()
            if not resolved.exists():
                missing_imports.append(f"{js_file.name} -> {rel_spec}")
            key = str(resolved)
            query_variants.setdefault(key, set()).add(query_tag)

    mismatched_queries = {
        Path(k).name: sorted(list(v)) for k, v in query_variants.items() if len(v) > 1
    }

    if missing_imports:
        has_failure = True
        checks.append(
            {
                "check": "es_module_resolution",
                "status": "FAIL",
                "details": f"Unresolved relative ES module imports: {missing_imports}",
            }
        )
    elif mismatched_queries:
        has_failure = True
        checks.append(
            {
                "check": "es_module_cache_consistency",
                "status": "FAIL",
                "details": f"Inconsistent ?v= cache-busting query strings across imports: {mismatched_queries}",
            }
        )
    else:
        checks.append(
            {
                "check": "es_module_graph",
                "status": "PASS",
                "details": "All relative ES module imports resolve cleanly with consistent cache query tags.",
            }
        )

    # 3. Check COOP/COEP-safe ONNX WASM numThreads guard if stem-engine.js is present
    stem_engine_path = src_dir / "js" / "stem-engine.js"
    if stem_engine_path.exists():
        se_text = stem_engine_path.read_text(encoding="utf-8", errors="ignore")
        if "crossOriginIsolated" in se_text:
            checks.append(
                {
                    "check": "coop_coep_wasm_threads_guard",
                    "status": "PASS",
                    "details": "crossOriginIsolated guard confirmed in stem-engine.js for GitHub Pages / static hosts.",
                }
            )
        else:
            has_failure = True
            checks.append(
                {
                    "check": "coop_coep_wasm_threads_guard",
                    "status": "FAIL",
                    "details": "stem-engine.js lacks window.crossOriginIsolated check before setting ort.env.wasm.numThreads.",
                }
            )

    # 4. Check PWA manifest & service worker if present
    manifest_path = src_dir / "manifest.json"
    sw_path = src_dir / "sw.js"
    if manifest_path.exists() and sw_path.exists():
        checks.append(
            {
                "check": "pwa_readiness",
                "status": "PASS",
                "details": "manifest.json and sw.js service worker present.",
            }
        )
    else:
        checks.append(
            {
                "check": "pwa_readiness",
                "status": "PARTIAL",
                "details": "Optional PWA manifest.json or sw.js not present in source_dir.",
            }
        )

    synced_files = 0
    if args.sync:
        if not args.deploy_dir:
            raise ValueError("--deploy-dir is required when --sync is specified.")
        if has_failure:
            raise RuntimeError("Audit reported FAIL items; refusing to sync broken build to deploy_dir.")
        deploy_path = Path(args.deploy_dir).resolve()
        synced_files = _mirror_tree(src_dir, deploy_path)

    result = {
        "source_dir": str(src_dir),
        "overall_status": "FAIL" if has_failure else "PASS",
        "checks": checks,
        "synced_to_deploy": bool(args.sync and not has_failure),
        "deploy_dir": str(Path(args.deploy_dir).resolve()) if args.deploy_dir else None,
        "synced_file_count": synced_files,
    }
    return result, has_failure


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Browser Audio AI Studio Skill Helper CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_env = sub.add_parser("check-env", help="Probe local PyTorch/Demucs/FFmpeg & Hugging Face ONNX reachability")
    p_env.add_argument("--skip-network", action="store_true", help="Skip remote Hugging Face HEAD probe")
    p_env.add_argument("--output", required=True, help="Output JSON file path")

    p_libs = sub.add_parser("fetch-libs", help="Download and verify bundled browser libraries (lamejs, jszip)")
    p_libs.add_argument("--target-dir", required=True, help="Web root directory where lib/ will be populated")
    p_libs.add_argument("--libs", required=True, help="Comma-separated list: lamejs,jszip or 'all'")
    p_libs.add_argument("--output", required=True, help="Output JSON file path")

    p_scaf = sub.add_parser("scaffold", help="Copy verified audio/AI/video/vault ES modules into target workspace")
    p_scaf.add_argument("--target-dir", required=True, help="Workspace or web project directory")
    p_scaf.add_argument(
        "--layout",
        required=True,
        choices=["three-folder", "existing"],
        help="'three-folder' creates files/, working/, completed/ (writes into working/); 'existing' writes directly into target-dir",
    )
    p_scaf.add_argument(
        "--modules",
        required=True,
        help="Comma-separated module groups: core,stems,fx,id3,lyrics,zip,video,vault,local-server or 'all'",
    )
    p_scaf.add_argument("--output", required=True, help="Output JSON file path")

    p_aud = sub.add_parser("audit-static", help="Audit ES module graph, stem DSP safety, PWA, and optionally mirror to deploy folder")
    p_aud.add_argument("--source-dir", required=True, help="Active web source directory (e.g. ./working)")
    p_aud.add_argument("--deploy-dir", default=None, help="Production static directory (e.g. ./completed)")
    p_aud.add_argument("--sync", action="store_true", help="Mirror source-dir into deploy-dir if all checks PASS")
    p_aud.add_argument("--output", required=True, help="Output JSON file path")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "check-env":
            data = cmd_check_env(args)
            write_output(data, args.output)
        elif args.command == "fetch-libs":
            data = cmd_fetch_libs(args)
            write_output(data, args.output)
        elif args.command == "scaffold":
            data = cmd_scaffold(args)
            write_output(data, args.output)
        elif args.command == "audit-static":
            data, failed = cmd_audit_static(args)
            write_output(data, args.output)
            if failed:
                sys.exit(1)
        else:
            print(f"Unknown command: {args.command}", file=sys.stderr)
            sys.exit(1)
    except (RateLimitError, RuntimeError, ValueError, FileNotFoundError) as exc:
        print(f"Error [{args.command}]: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
