from app.core.enums import ApplicationStatus
from pydantic import BaseModel


#how incoming json request body should be interpreted
class JobApplication(BaseModel):
    company: str 
    position: str 
    status: ApplicationStatus
