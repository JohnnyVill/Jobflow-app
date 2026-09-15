# import datetime
import os
from collections.abc import AsyncGenerator

# from pwdlib import PasswordHash
# from sqlalchemy import Enum, String, UniqueConstraint, text, ForeignKey
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
# from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import DeclarativeBase
# from sqlalchemy.types import TIMESTAMP

# from app.db.models.application import ApplicationStatus

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_async_engine(DATABASE_URL)


#Session object maker
async_session_local = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False
)


async def get_db() -> AsyncGenerator[AsyncSession]:
    async with async_session_local() as session:
        yield session

#Table creation layout
class Base(DeclarativeBase):
    pass

# class Application(Base):
#     __tablename__ = "applications"
#     __table_args__ = (
#         UniqueConstraint(
#             "user_id",
#             "company",
#             "position",
#             name="uq_application_user_company_position"
#         ),
#     )
#     id: Mapped[int] = mapped_column(primary_key=True)
#     company: Mapped[str] = mapped_column(String(255), nullable=False)
#     position: Mapped[str] = mapped_column(String(255), nullable=False)
#     user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
#     status: Mapped[ApplicationStatus] = mapped_column(Enum(ApplicationStatus), nullable=False)
#     user: Mapped["User"] = relationship(back_populates="applications")

# class User(Base):
#     __tablename__ = "users"

#     id: Mapped[int] = mapped_column(primary_key=True)
#     email: Mapped[str] = mapped_column(
#         String(255), 
#         nullable=False, 
#         unique=True
#     )
#     applications: Mapped[list["Application"]] = relationship(back_populates="user", passive_deletes=True)
#     password_hash: Mapped[str] = mapped_column(
#         String(255), 
#         deferred=True, 
#         nullable=False
#     )
#     @hybrid_property
#     def password(self):
#         """Getter prevents reading the plain text password"""
#         raise AttributeError("Password is not a readable attribute")

#     @password.setter
#     def password(self, plaintext_password: str) -> None:
#         password_hash = PasswordHash.recommended()
#         hashed = password_hash.hash(plaintext_password)
#         self.password_hash = hashed

#     def check_password(self, plaintext_password: str) -> bool:
#         password_hash = PasswordHash.recommended()
#         return password_hash.verify(plaintext_password, self.password_hash)
        
#     created_at: Mapped[datetime.datetime] = mapped_column(
#         TIMESTAMP(timezone=True), 
#         nullable = False, 
#         server_default=text('now()')
#     )
