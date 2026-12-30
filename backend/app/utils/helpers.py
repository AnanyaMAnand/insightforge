import re
import uuid
from pathlib import Path


def generate_storage_filename(original_filename: str) -> str:
    """Create a collision-resistant safe filename."""

    extension = Path(original_filename).suffix.lower()

    safe_stem = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        Path(original_filename).stem,
    )

    return f"{uuid.uuid4().hex}_{safe_stem}{extension}"


def clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(value, maximum))


def safe_float(value) -> float | None:
    try:
        result = float(value)

        if result != result:
            return None

        return result
    except (TypeError, ValueError):
        return None


def percentage_change(
    current: float,
    previous: float,
) -> float | None:
    if previous == 0:
        return None

    return ((current - previous) / abs(previous)) * 100