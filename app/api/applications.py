from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.enums import ApplicationStatus
from app.db.database import get_db
from app.db.models.user import User
from app.schemas.application import JobApplication
from app.services.application_service import (
    create_application,
    delete_application,
    get_application,
    get_applications,
    status_update_application,
)

applications_router = APIRouter(
    prefix="/applications",
    tags = ["applications"]
)

DbSession = Annotated[AsyncSession, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]

@applications_router.get("")
async def get_all_applications(
    current_user: CurrentUser,
    db: DbSession,
    status: ApplicationStatus| None = None,
    offset: Annotated[int, Query(ge=0, le=2**63 - 1)] = 0,
    limit: Annotated[int, Query(ge=1, le=20)] = 20,
):
    return await get_applications(db, user_id=current_user.id, offset=offset, limit=limit, status_search = status)


@applications_router.get("/{application_id}")
async def get_app(current_user: CurrentUser, application_id : int, db: DbSession):
    application = await get_application(current_user.id, application_id, db)

    if application:
        return application
    raise HTTPException(status_code=404, detail="Application not found")

@applications_router.patch("/{application_id}")
async def status_update(current_user: CurrentUser, application_id: int, status: ApplicationStatus, db: DbSession):
    application = await status_update_application(current_user.id, application_id, status, db)
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return application



@applications_router.post("")
async def make_application(current_user: CurrentUser, application : JobApplication, db: DbSession):
    user_id = current_user.id
    success = await create_application(user_id, application, db)

    if success:
        return success
    raise HTTPException(status_code=409, detail="Duplicate Request")


@applications_router.delete("/{application_id}")
async def delete(current_user: CurrentUser, application_id: int, db: DbSession):
    success = await delete_application(current_user.id, application_id, db)
    if success:
        return {"message": "Item deleted"}
    raise HTTPException(status_code=404, detail="Application not found")

