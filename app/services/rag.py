from datetime import date

from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.schemas import BookingDetails, ChatResponse
from app.services import booking, embeddings, llm, memory, vector_store

SYSTEM_PROMPT = """You are a helpful assistant.
Answer questions using only the context below. If the answer is not in the context, \
say you don't know.
You can also book interviews. You need the user's name, email, date and time. Ask for \
any missing detail and never invent one. When you have all four, call book_interview.
Today's date is {today}.

Context:
{context}"""

CONDENSE_PROMPT = (
    "Rewrite the last user message as a standalone search query, using the "
    "conversation for missing references. Reply with the query only."
)


def condense_query(history: list[dict[str, str]], message: str) -> str:
    """Turn a follow-up message into a query that makes sense on its own."""
    if not history:
        return message
    transcript = "\n".join(f"{m['role']}: {m['content']}" for m in history)
    reply = llm.complete(
        [
            {"role": "system", "content": CONDENSE_PROMPT},
            {"role": "user", "content": f"{transcript}\nuser: {message}"},
        ]
    )
    return reply.content or message


def answer_message(db: Session, session_id: str, message: str) -> ChatResponse:
    """Retrieve context, generate a reply and handle an interview booking."""
    history = memory.get_history(session_id)

    query = condense_query(history, message)
    chunks = vector_store.search_chunks(embeddings.embed_texts([query])[0])

    system = SYSTEM_PROMPT.format(
        today=date.today().strftime("%A, %Y-%m-%d"), context="\n\n".join(chunks)
    )
    reply = llm.complete(
        [
            {"role": "system", "content": system},
            *history,
            {"role": "user", "content": message},
        ],
        tools=[booking.BOOKING_TOOL],
    )

    answer = reply.content or ""
    details: BookingDetails | None = None
    call = reply.tool_calls[0] if reply.tool_calls else None
    if call and call.type == "function" and call.function.name == "book_interview":
        try:
            details = BookingDetails.model_validate_json(call.function.arguments)
        except ValidationError as error:
            fields = ", ".join(
                str(item["loc"][0]) for item in error.errors() if item["loc"]
            )
            answer = (
                f"I couldn't book that. Please check these details: {fields or 'all'}."
            )
        else:
            booking.save_booking(db, session_id, details)
            answer = (
                f"Interview booked for {details.name} ({details.email}) on "
                f"{details.date} at {details.time:%H:%M}."
            )

    memory.save_turn(session_id, message, answer)
    return ChatResponse(session_id=session_id, answer=answer, booking=details)
