from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter

from pydantic import BaseModel, ConfigDict, Field


router = APIRouter(prefix="/loans", tags=["loans"])


class LoanCreate(BaseModel):
    applicant_name: str = Field(..., min_length=1, max_length=255)
    amount: Decimal = Field(..., gt=0)
    tenure_months: int = Field(..., gt=0)
    employment_status: str = Field(..., min_length=1, max_length=50)


class LoanUpdate(BaseModel):
    applicant_name: str | None = Field(None, min_length=1, max_length=255)
    amount: Decimal | None = Field(None, gt=0)
    tenure_months: int | None = Field(None, gt=0)
    employment_status: str | None = Field(None, min_length=1, max_length=50)


class LoanResponse(BaseModel):
    id: int
    applicant_name: str
    amount: Decimal
    tenure_months: int
    employment_status: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


@router.post("/", response_model=LoanResponse)
def create_loan(loan: LoanCreate):
    pass


@router.get("/", response_model=list[LoanResponse])
def get_loans():
    pass


@router.get("/{loan_id}", response_model=LoanResponse)
def get_loan(loan_id: int):
    pass


@router.patch("/{loan_id}", response_model=LoanResponse)
def update_loan(loan_id: int, loan: LoanUpdate):
    pass