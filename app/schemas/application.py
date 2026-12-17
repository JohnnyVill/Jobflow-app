from datetime import date

from pydantic import BaseModel, Field, HttpUrl

from app.core.enums import ApplicationStatus


#how incoming json request body should be interpreted
class JobApplication(BaseModel):
    company: str 
    position: str 
    status: ApplicationStatus
    applied_date: date = Field(default_factory=date.today)
    source: str = Field(default="Unknown", max_length=100)
    job_listing_url: HttpUrl | None = None
    employer_application_url: HttpUrl | None = None
