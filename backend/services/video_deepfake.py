"""
SurakshaNet — Video Deepfake Detection Pipeline (Phase 11)
Frame sampling → image pipeline reuse → audio extraction → audio pipeline reuse.
Ref: Phase 11 Steps 11.1–11.8
"""

import logging
from typing import Dict, Any, List

from backend.services.image_deepfake import analyze_image
from backend.services.audio_clone import analyze_audio
from backend.utils.hashing import sha256_hash
from backend.data.red_flag_codes import PARTIAL_ANALYSIS, LOW_QUALITY_INPUT

logger = logging.getLogger(__name__)

# Number of frames to sample from video
FRAME_SAMPLE_COUNT = 5


async def analyze_video(
    video_bytes: bytes,
    language_hint: str = "auto"
) -> Dict[str, Any]:
    """
    Video deepfake detection pipeline.
    
    Flow:
    1. Compute content hash
    2. Extract sample frames → run through image deepfake pipeline
    3. Extract audio track → run through audio pipeline
    4. Merge visual + audio findings
    5. Compute combined risk score
    """
    content_hash = sha256_hash(str(len(video_bytes)))

    frame_results = []
    audio_result = None
    is_partial = False

    # Step 2: Extract and analyze frames
    try:
        frames = await _extract_frames(video_bytes)
        for i, frame_bytes in enumerate(frames[:FRAME_SAMPLE_COUNT]):
            frame_result = await analyze_image(frame_bytes)
            frame_results.append(frame_result)
            logger.info(f"Frame {i+1}/{len(frames)} analyzed, risk: {frame_result['risk_score']}")
    except Exception as e:
        logger.warning(f"Frame extraction failed: {type(e).__name__}")
        is_partial = True

    # Step 3: Extract and analyze audio
    try:
        audio_bytes_track = await _extract_audio(video_bytes)
        if audio_bytes_track:
            audio_result = await analyze_audio(audio_bytes_track, language_hint)
    except Exception as e:
        logger.warning(f"Audio extraction failed: {type(e).__name__}")
        is_partial = True

    # Step 4: Merge findings
    all_red_flags: List[Dict] = []
    frame_risk_scores = []

    for fr in frame_results:
        for flag in fr.get("red_flags", []):
            all_red_flags.append(flag)
        frame_risk_scores.append(fr.get("risk_score", 0))

    if audio_result:
        for flag in audio_result.get("red_flags", []):
            all_red_flags.append(flag)

    # Deduplicate red flags (keep highest confidence per code)
    best_flags = {}
    for flag in all_red_flags:
        code = flag["code"]
        if code not in best_flags or flag["confidence"] > best_flags[code]["confidence"]:
            best_flags[code] = flag

    unique_flags = sorted(best_flags.values(), key=lambda f: f["confidence"], reverse=True)

    # Add partial analysis flag if needed
    if is_partial:
        unique_flags.append({"code": PARTIAL_ANALYSIS, "confidence": 1.0, "detail": None})

    # Step 5: Compute combined risk score
    frame_avg = sum(frame_risk_scores) / max(len(frame_risk_scores), 1)
    audio_risk = audio_result.get("risk_score", 0) if audio_result else 0

    # Weighted: 70% visual, 30% audio
    combined_risk = int(frame_avg * 0.7 + audio_risk * 0.3)
    combined_risk = min(100, max(0, combined_risk))

    language = audio_result.get("language", "en") if audio_result else "en"

    return {
        "risk_score": combined_risk,
        "red_flags": unique_flags,
        "content_hash": content_hash,
        "language": language,
        "embedded_urls": [],
        "is_partial": is_partial,
        "pipeline": "video"
    }


async def _extract_frames(video_bytes: bytes) -> List[bytes]:
    """
    Extract sample frames from video using ffmpeg.
    Falls back to empty list if ffmpeg is unavailable.
    """
    try:
        import subprocess
        import tempfile
        import os
        import glob

        with tempfile.TemporaryDirectory() as tmpdir:
            video_path = os.path.join(tmpdir, "input.mp4")
            with open(video_path, "wb") as f:
                f.write(video_bytes)

            # Extract frames at even intervals
            frame_pattern = os.path.join(tmpdir, "frame_%03d.jpg")
            subprocess.run(
                [
                    "ffmpeg", "-i", video_path,
                    "-vf", f"select='not(mod(n\\,30))',setpts=N/FRAME_RATE/TB",
                    "-frames:v", str(FRAME_SAMPLE_COUNT),
                    "-q:v", "2",
                    frame_pattern
                ],
                capture_output=True,
                timeout=30
            )

            frame_files = sorted(glob.glob(os.path.join(tmpdir, "frame_*.jpg")))
            frames = []
            for fp in frame_files[:FRAME_SAMPLE_COUNT]:
                with open(fp, "rb") as f:
                    frames.append(f.read())

            return frames

    except Exception as e:
        logger.warning(f"Frame extraction failed: {type(e).__name__}")
        return []


async def _extract_audio(video_bytes: bytes) -> bytes:
    """
    Extract audio track from video using ffmpeg.
    Returns raw audio bytes or None.
    """
    try:
        import subprocess
        import tempfile
        import os

        with tempfile.TemporaryDirectory() as tmpdir:
            video_path = os.path.join(tmpdir, "input.mp4")
            audio_path = os.path.join(tmpdir, "audio.wav")

            with open(video_path, "wb") as f:
                f.write(video_bytes)

            subprocess.run(
                [
                    "ffmpeg", "-i", video_path,
                    "-vn", "-acodec", "pcm_s16le",
                    "-ar", "16000", "-ac", "1",
                    audio_path
                ],
                capture_output=True,
                timeout=30
            )

            if os.path.exists(audio_path):
                with open(audio_path, "rb") as f:
                    return f.read()

        return None

    except Exception as e:
        logger.warning(f"Audio extraction failed: {type(e).__name__}")
        return None
