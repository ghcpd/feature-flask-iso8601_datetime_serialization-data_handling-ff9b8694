from datetime import datetime
from datetime import timezone

from celery.result import AsyncResult
from flask import Blueprint
from flask import request

from . import tasks

bp = Blueprint("tasks", __name__, url_prefix="/tasks")


def _utcnow() -> datetime:
    """Return the current UTC time as a timezone-aware datetime."""
    return datetime.now(timezone.utc)


@bp.get("/result/<id>")
def result(id: str) -> dict[str, object]:
    result = AsyncResult(id)
    ready = result.ready()
    return {
        "ready": ready,
        "successful": result.successful() if ready else None,
        "value": result.get() if ready else result.result,
        "checked_at": _utcnow(),
    }


@bp.post("/add")
def add() -> dict[str, object]:
    a = request.form.get("a", type=int)
    b = request.form.get("b", type=int)

    if a is None or b is None:
        return {"error": "Both 'a' and 'b' are required integer parameters",
                "submitted_at": _utcnow()}

    result = tasks.add.delay(a, b)
    return {"result_id": result.id, "submitted_at": _utcnow()}


@bp.post("/block")
def block() -> dict[str, object]:
    result = tasks.block.delay()
    return {"result_id": result.id, "submitted_at": _utcnow()}


@bp.post("/process")
def process() -> dict[str, object]:
    total = request.form.get("total", type=int)

    if total is None or total < 1:
        return {"error": "'total' must be a positive integer",
                "submitted_at": _utcnow()}

    result = tasks.process.delay(total=total)
    return {"result_id": result.id, "submitted_at": _utcnow()}
