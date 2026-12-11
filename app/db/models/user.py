import datetime
from typing import TYPE_CHECKING

from pwdlib import PasswordHash
from sqlalchemy import String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import TIMESTAMP

from app.db.database import Base

if TYPE_CHECKING:
    from app.db.models.application import Application

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(
        String(255), 
        nullable=False, 
        unique=True
    )
    applications: Mapped[list["Application"]] = relationship(back_populates="user", passive_deletes=True)
    password_hash: Mapped[str] = mapped_column(
        String(255), 
        deferred=True, 
        nullable=False
    )
    @property
    def password(self):
        """Getter prevents reading the plain text password"""
        raise AttributeError("Password is not a readable attribute")

    @password.setter
    def password(self, plaintext_password: str) -> None:
        password_hash = PasswordHash.recommended()
        hashed = password_hash.hash(plaintext_password)
        self.password_hash = hashed

    def check_password(self, plaintext_password: str) -> bool:
        password_hash = PasswordHash.recommended()
        return password_hash.verify(plaintext_password, self.password_hash)
        
    created_at: Mapped[datetime.datetime] = mapped_column(
        TIMESTAMP(timezone=True), 
        nullable = False, 
        server_default=text('now()')
    )
