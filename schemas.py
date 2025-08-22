from pydantic import BaseModel

class ATSRequest(BaseModel):
    jd_text: str
    resume_text: str