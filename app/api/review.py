from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.db.session import get_db
from app.services.review_service import handle_review

router = APIRouter()


class ReviewRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: str = Field(..., min_length=1)
    business_id: int


@router.post("/review")
def submit_review(
    review: ReviewRequest,
    db: Session = Depends(get_db)
):
    return handle_review(
        db=db,
        rating=review.rating,
        comment=review.comment,
        business_id=review.business_id
    )