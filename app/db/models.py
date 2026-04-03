from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.session import Base


class Business(Base):
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    google_review_url = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    reviews = relationship("Review", back_populates="business")


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)

    business_id = Column(Integer, ForeignKey("businesses.id"))

    created_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="reviews")


class ReviewToken(Base):
    __tablename__ = "review_tokens"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String, unique=True, index=True)

    business_id = Column(Integer, ForeignKey("businesses.id"))

    created_at = Column(DateTime, default=datetime.utcnow)
