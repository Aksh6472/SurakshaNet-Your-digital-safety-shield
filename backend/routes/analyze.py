"""
SurakshaNet — Analyze Route
POST /v1/analyze — Submit content for AI-powered scam/deepfake analysis.
Ref: Phase 5 Step 5.3
"""

import uuid
import base64
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from backend.schemas.request import AnalyzeRequest, ContentType
from backend.schemas.response import AnalysisResponse, AsyncAcceptedResponse
from backend.schemas.errors import RateLimitError
from backend.services.session import get_or_create_session, check_rate_limit, increment_request_count
from backend.services.cache import cache_service
from backend.services.text_analysis import analyze_text
from backend.services.url_analysis import analyze_url
from backend.services.screenshot_ocr import analyze_screenshot
from backend.services.image_deepfake import analyze_image
from backend.services.audio_clone import analyze_audio
from backend.services.video_deepfake import analyze_video
from backend.services.result_aggregator import aggregate_results
from backend.services.response_composer import compose_response
from backend.utils.hashing import sha256_hash

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1", tags=["Analysis"])

# Synchronous content types (respond in <2s)
SYNC_TYPES = {ContentType.TEXT, ContentType.URL}


@router.post("/analyze", response_model=None)
async def analyze_content(request: AnalyzeRequest):
    """
    Submit suspicious content for AI-powered analysis.
    
    - **Text/URL**: Synchronous response (200 OK with full result)
    - **Media**: Asynchronous response (202 Accepted with status URL)
    
    Rate limit: 30 requests per session per minute.
    """
    # Session management
    session_id = get_or_create_session(request.session_id)

    # Rate limiting
    if not check_rate_limit(session_id):
        raise HTTPException(
            status_code=429,
            detail={
                "error": "rate_limit_exceeded",
                "message": "Too many requests. Please wait before trying again."
            }
        )

    increment_request_count(session_id)
    request_id = str(uuid.uuid4())

    logger.info(
        f"Analysis request received",
        extra={
            "request_id": request_id,
            "content_type": request.content_type.value,
        }
    )

    # Check cache for text/URL (synchronous types)
    if request.content_type in SYNC_TYPES:
        content_hash = sha256_hash(request.payload)
        cached_result = await cache_service.get(content_hash)
        if cached_result:
            cached_result["request_id"] = request_id
            return cached_result

    # Route to appropriate pipeline
    if request.content_type == ContentType.TEXT:
        return await _handle_text(request_id, request)
    elif request.content_type == ContentType.URL:
        return await _handle_url(request_id, request)
    elif request.content_type == ContentType.SCREENSHOT:
        return await _handle_screenshot(request_id, request)
    elif request.content_type == ContentType.IMAGE:
        return await _handle_image(request_id, request)
    elif request.content_type == ContentType.AUDIO:
        return await _handle_audio(request_id, request)
    elif request.content_type == ContentType.VIDEO:
        return await _handle_video(request_id, request)
    else:
        raise HTTPException(status_code=400, detail={"error": "validation_error", "message": f"Unsupported content type: {request.content_type}"})


async def _handle_text(request_id: str, request: AnalyzeRequest) -> dict:
    """Handle synchronous text analysis."""
    pipeline_results = []

    # Text analysis
    text_result = await analyze_text(request.payload, request.language_hint.value)
    pipeline_results.append(text_result)

    # If embedded URLs found, also run URL analysis
    for url in text_result.get("embedded_urls", [])[:3]:
        url_result = await analyze_url(url)
        if url_result.get("risk_score", 0) > 10:
            pipeline_results.append(url_result)

    # Aggregate and compose
    aggregated = aggregate_results(pipeline_results)
    response = compose_response(request_id, aggregated, "text")

    # Cache the result
    content_hash = text_result.get("content_hash", "")
    if content_hash:
        await cache_service.set(content_hash, response.model_dump())

    return response.model_dump()


async def _handle_url(request_id: str, request: AnalyzeRequest) -> dict:
    """Handle synchronous URL analysis."""
    url_result = await analyze_url(request.payload)
    aggregated = aggregate_results([url_result])
    response = compose_response(request_id, aggregated, "url")

    content_hash = url_result.get("content_hash", "")
    if content_hash:
        await cache_service.set(content_hash, response.model_dump())

    return response.model_dump()


async def _handle_screenshot(request_id: str, request: AnalyzeRequest) -> dict:
    """Handle screenshot analysis (processed inline for hackathon demo)."""
    try:
        image_bytes = base64.b64decode(request.payload)
    except Exception:
        raise HTTPException(status_code=400, detail={"error": "validation_error", "message": "Invalid base64 image data"})

    result = await analyze_screenshot(image_bytes, request.language_hint.value)
    aggregated = aggregate_results([result])
    response = compose_response(request_id, aggregated, "screenshot")
    return response.model_dump()


async def _handle_image(request_id: str, request: AnalyzeRequest) -> dict:
    """Handle image deepfake analysis."""
    try:
        image_bytes = base64.b64decode(request.payload)
    except Exception:
        raise HTTPException(status_code=400, detail={"error": "validation_error", "message": "Invalid base64 image data"})

    result = await analyze_image(image_bytes)
    aggregated = aggregate_results([result])
    response = compose_response(request_id, aggregated, "image")
    return response.model_dump()


async def _handle_audio(request_id: str, request: AnalyzeRequest) -> dict:
    """Handle audio analysis."""
    try:
        audio_bytes = base64.b64decode(request.payload)
    except Exception:
        raise HTTPException(status_code=400, detail={"error": "validation_error", "message": "Invalid base64 audio data"})

    result = await analyze_audio(audio_bytes, request.language_hint.value)
    aggregated = aggregate_results([result])
    response = compose_response(request_id, aggregated, "audio")
    return response.model_dump()


async def _handle_video(request_id: str, request: AnalyzeRequest) -> dict:
    """Handle video analysis."""
    try:
        video_bytes = base64.b64decode(request.payload)
    except Exception:
        raise HTTPException(status_code=400, detail={"error": "validation_error", "message": "Invalid base64 video data"})

    result = await analyze_video(video_bytes, request.language_hint.value)
    aggregated = aggregate_results([result])
    response = compose_response(request_id, aggregated, "video")
    return response.model_dump()
