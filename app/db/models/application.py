from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, Enum, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import ApplicationStatus
from app.db.database import Base

if TYPE_CHECKING:
    from app.db.models.user import User

class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "company",
            "position",
            name="uq_application_user_company_position"
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    company: Mapped[str] = mapped_column(String(255), nullable=False)
    position: Mapped[str] = mapped_column(String(255), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[ApplicationStatus] = mapped_column(Enum(ApplicationStatus), nullable=False)
    user: Mapped["User"] = relationship(back_populates="applications")
    applied_date: Mapped[date] = mapped_column(Date, nullable=False, default=date.today)
    source: Mapped[str] = mapped_column(
        String(100), nullable=False, default="Unknown", server_default="Unknown"
    )
    job_listing_url: Mapped[str | None] = mapped_column(String(2048))
    employer_application_url: Mapped[str | None] = mapped_column(String(2048))
