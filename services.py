"""Distance, priority and photo helpers."""
import math
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import HTTPException

UPLOADS = Path(os.getenv("UPLOAD_DIR", Path(__file__).parent / "uploads"))
UPLOADS.mkdir(parents=True, exist_ok=True)
MAX_PHOTO = 5 * 1024 * 1024


def distance_m(lat1, lng1, lat2, lng2):
    """Haversine distance in metres."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lng2 - lng1) / 2) ** 2)
    return 2 * 6_371_000 * math.asin(math.sqrt(a))


def priority(report_count, severity, created_at):
    """More reports, higher severity and longer waiting all raise the score."""
    age = (datetime.now(timezone.utc) - datetime.fromisoformat(created_at)).days
    return report_count * 10 + severity * 5 + min(age, 30)


def save_photo(photo):
    data = photo.file.read(MAX_PHOTO + 1)
    if len(data) > MAX_PHOTO:
        raise HTTPException(413, "Photo must be 5 MB or smaller")
    if data.startswith(b"\xff\xd8\xff"):
        ext = ".jpg"
    elif data.startswith(b"\x89PNG\r\n\x1a\n"):
        ext = ".png"
    else:
        raise HTTPException(415, "Photo must be JPEG or PNG")
    name = uuid.uuid4().hex + ext
    (UPLOADS / name).write_bytes(data)
    return name