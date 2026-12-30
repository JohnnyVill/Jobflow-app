from sqlalchemy import delete, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import ApplicationStatus
from app.db.models.application import Application
from app.schemas.application import JobApplication


async def create_application(userId: int, application: JobApplication, db: AsyncSession):
    #check if application already exist
    try:
        
        new_application = Application(
            user_id=userId,
            company=application.company,
            position=application.position,
            status=application.status,
            source=application.source,
            applied_date=application.applied_date,
            job_listing_url=str(application.job_listing_url) if application.job_listing_url else None,
            employer_application_url=(
                str(application.employer_application_url) if application.employer_application_url else None
            ),
        )
        db.add(new_application)
        await db.commit()
        await db.refresh(new_application)
        return new_application
    except IntegrityError:
        await db.rollback()
        return None


async def get_applications(db: AsyncSession, *, user_id: int, offset: int, limit: int, status_search:ApplicationStatus | None = None):
    statement = (
        select(Application)
        .where(Application.user_id == user_id)
    )

    if status_search:
        statement = statement.where(Application.status == status_search)

    statement = (
        statement
        .order_by(Application.id)
        .offset(offset)
        .limit(limit)
    )
    applications = await db.execute(statement)
    return applications.scalars().all()

    
async def get_application(user_id: int, application_id: int, db: AsyncSession):
    statement = select(Application).where(Application.user_id == user_id, Application.id == application_id)
    application = await db.execute(statement)
    return application.scalar_one_or_none()

async def status_update_application(user_id: int, application_id: int, updated_status: ApplicationStatus, db: AsyncSession):
    result = await db.execute(
        update(Application)
        .where(Application.user_id == user_id, Application.id == application_id)
        .values(status = updated_status)
        .returning(Application)
    )
    updated_application = result.scalar_one_or_none()
    await db.commit()
    return updated_application

async def delete_application(user_id:int, application_id: int, db: AsyncSession):
    result = await db.execute(
        delete(Application)
        .where(Application.user_id == user_id, Application.id == application_id)
        .returning(Application.id, Application.company, Application.position)
    )
    deleted_application = result.first()
    await db.commit()
    return deleted_application
