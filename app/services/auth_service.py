from typing import Annotated

from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import undefer

from app.db.database import get_db
from app.db.models.user import User
from app.schemas.users import UserCreation

DbSession = Annotated[AsyncSession, Depends(get_db)]

async def register_user(user: UserCreation, db: AsyncSession):
    try:
        async with db.begin():
            new_user = User(email = user.email)
            new_user.password = user.password

            db.add(new_user)
            return new_user
    except IntegrityError:
        return None

async def get_user(user_id: int, db: AsyncSession):
    statement = select(User).where(User.id == user_id)
    current_user = await db.execute(statement)
    return current_user.scalar_one_or_none()


async def authenticate_user(credentials: UserCreation,db:AsyncSession):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid email or password",
        headers={"WWW-Authenticate": "Bearer"},
    )
    #Selecting the User table and checking if the credential pass match and email the table
    result = await db.execute(
        select(User)
        .options(undefer(User.password_hash))
        .where(User.email == credentials.email)
    )

    user = result.scalar_one_or_none()
    #check if user is valid and if the password is valid for that user
    if user is None:
        #still check user here to prevent timing attacks
        raise credentials_exception
    if not user.check_password(credentials.password):
        raise credentials_exception

    return user

