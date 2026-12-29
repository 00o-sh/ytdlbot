"""Thin wrappers around the ffmpeg and ffprobe programs."""

import json
import subprocess


class MediaError(Exception):
    """ffmpeg or ffprobe failed."""


def _run(args) -> bytes:
    result = subprocess.run([str(arg) for arg in args], stdin=subprocess.DEVNULL, capture_output=True)
    if result.returncode:
        raise MediaError(f"{args[0]}: {result.stderr.decode(errors='replace')[-2000:]}")
    return result.stdout


def _as_file(path) -> str:
    """Keep ffmpeg from reading a file name as an option or a protocol."""
    return f"file:{path}"


def probe(path, select_streams=None) -> dict:
    args = ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json"]
    if select_streams:
        args += ["-select_streams", select_streams]
    return json.loads(_run([*args, _as_file(path)]))


def save_thumbnail(source, target, at_second) -> None:
    """Save one frame, at most 300 pixels on its longest side."""
    scale = "scale='if(gt(iw,ih),300,-1)':'if(gt(iw,ih),-1,300)'"
    _run(["ffmpeg", "-ss", at_second, "-i", _as_file(source), "-vf", scale, "-frames:v", "1", _as_file(target)])


def extract_audio(source, target) -> None:
    _run(["ffmpeg", "-i", _as_file(source), "-vn", _as_file(target)])
