from uuid import UUID

from fastapi import APIRouter, status

from app.api.dependencies import CurrentUser, DBSession
from app.schemas import FeedbackRequest
from app.services.feedback_service import upsert_message_feedback

router = APIRouter(prefix="/messages", tags=["feedback"])


@router.post("/{message_id}/feedback", status_code=status.HTTP_200_OK)
async def submit_feedback(
    message_id: UUID,
    payload: FeedbackRequest,
    user: CurrentUser,
    session: DBSession,
) -> dict[str, object]:
    fb = await upsert_message_feedback(
        session=session,
        message_id=message_id,
        tenant_id=user.tenant_id,
        user_id=user.id,
        rating=payload.rating,
        comment=payload.comment,
    )
    return {
        "id": str(fb.id),
        "message_id": str(fb.message_id),
        "rating": fb.rating,
        "comment": fb.comment,
    }
