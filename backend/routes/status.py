"""
SurakshaNet — Status Route
GET /v1/status/{request_id} — Poll async request status.
"""

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/v1", tags=["Status"])

# In-memory store for async results (Firestore in production)
_async_results = {}


def store_async_result(request_id: str, result: dict):
    """Store a completed async result for polling."""
    _async_results[request_id] = result


@router.get("/status/{request_id}")
async def get_status(request_id: str):
    """Poll the status of an asynchronous analysis request."""
    if request_id in _async_results:
        result = _async_results[request_id]
        return {
            "request_id": request_id,
            "status": "complete",
            "result": result
        }

    # Check if request is still processing
    return {
        "request_id": request_id,
        "status": "processing",
        "stage": "analysis",
        "progress_message": "Your content is being analyzed..."
    }
