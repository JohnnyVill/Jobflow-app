from pydantic import BaseModel

from app.core.enums import ApplicationStatus


#how incoming json request body should be interpreted
class JobApplication(BaseModel):
    company: str 
    position: str 
    status: ApplicationStatus
