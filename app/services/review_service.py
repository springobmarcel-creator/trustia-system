from app.db.models import Review
from sqlalchemy.orm import Session


def handle_review(db: Session, rating: int, comment: str, business_id: int):
    try:
        # 💾 Bewertung speichern
        review = Review(
            rating=rating,
            comment=comment,
            business_id=business_id
        )

        db.add(review)
        db.commit()
        db.refresh(review)

        # 🟢 Positive Bewertung (4-5)
        if rating >= 4:
            return {
                "status": "positive",
                "redirect": True,
                "google_url": "https://g.page/r/YOUR_GOOGLE_LINK/review"
            }

        # 🔴 Negative Bewertung (1-3)
        return {
            "status": "negative",
            "redirect": False,
            "message": "Danke für dein Feedback! Wir melden uns ggf. bei dir."
        }

    except Exception as e:
        db.rollback()  # ❗ ganz wichtig
        return {
            "status": "error",
            "message": str(e)
        }