from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    headline: Mapped[str] = mapped_column(String(160), default="LinkedIn Personal Brand Builder")
    primary_role: Mapped[str | None] = mapped_column(String(160), nullable=True)
    current_company: Mapped[str | None] = mapped_column(String(160), nullable=True)
    current_education: Mapped[str | None] = mapped_column(String(220), nullable=True)
    avatar_url: Mapped[str] = mapped_column(String(500), default="https://images.unsplash.com/photo-1542909168-82c3e7fdca5c?auto=format&fit=crop&w=240&q=80")
    linkedin_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    location: Mapped[str] = mapped_column(String(120), default="Remote")
    linkedin_member_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    linkedin_access_token: Mapped[str | None] = mapped_column(Text, nullable=True)
    linkedin_refresh_token: Mapped[str | None] = mapped_column(Text, nullable=True)
    linkedin_token_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    linkedin_connected: Mapped[bool] = mapped_column(Boolean, default=False)
    linkedin_connected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    linkedin_profile_document_uploaded: Mapped[bool] = mapped_column(Boolean, default=False)
    linkedin_profile_document_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    linkedin_about: Mapped[str | None] = mapped_column(Text, nullable=True)
    linkedin_skills: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    skills: Mapped[list["Skill"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    posts: Mapped[list["Post"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    resumes: Mapped[list["Resume"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    jobs: Mapped[list["Job"]] = relationship(back_populates="user", cascade="all, delete-orphan")
