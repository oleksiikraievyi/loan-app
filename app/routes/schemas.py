from pydantic import BaseModel
from pydantic import Field


# setting validations in model itself
# additionally we can use Depends and raise ValidationError from there
class ApplicationRequest(BaseModel):
    applicant_id: str
    amount: int = Field(gt=0)
    term_months: int = Field(ge=1, le=60)


class GetApplicantResponse(BaseModel):
    id: str
    applicant_id: str
    amount: int
    term_months: int
    status: str
