from typing import Any

from sqlalchemy.orm import Session

from app.database import Booking
from app.schemas import BookingDetails

BOOKING_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "book_interview",
        "description": (
            "Book an interview. Call only after the user has given all of: "
            "name, email, date and time."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "email": {"type": "string"},
                "date": {"type": "string", "description": "YYYY-MM-DD"},
                "time": {"type": "string", "description": "HH:MM, 24-hour"},
            },
            "required": ["name", "email", "date", "time"],
        },
    },
}


def save_booking(db: Session, session_id: str, details: BookingDetails) -> None:
    db.add(Booking(session_id=session_id, **details.model_dump()))
    db.commit()
