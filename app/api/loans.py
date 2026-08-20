from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.models.loan import Loan
from app.models.user import User
from app.services.audit import LOAN_ACCESS_DENIED, LOAN_CREATED, audit_event
from app.services.database import get_db
from app.api.auth import get_current_user


router = APIRouter(
    prefix="/loans",
    tags=["loans"],
)


# -------------------------
# Request / Response Models
# -------------------------

class LoanCreate(BaseModel):
    applicant_name: str = Field(
        ...,
        min_length=1,
        max_length=255,
    )
    amount: Decimal = Field(
        ...,
        gt=0,
    )
    tenure_months: int = Field(
        ...,
        gt=0,
    )
    employment_status: str = Field(
        ...,
        min_length=1,
        max_length=50,
    )

    # Reject fields such as:
    # id, user_id, status, created_at, updated_at
    model_config = ConfigDict(extra="forbid")


class LoanUpdate(BaseModel):
    applicant_name: str | None = Field(
        None,
        min_length=1,
        max_length=255,
    )
    amount: Decimal | None = Field(
        None,
        gt=0,
    )
    tenure_months: int | None = Field(
        None,
        gt=0,
    )
    employment_status: str | None = Field(
        None,
        min_length=1,
        max_length=50,
    )

    # Customers cannot update status.
    model_config = ConfigDict(extra="forbid")


class LoanResponse(BaseModel):
    id: int
    user_id: int
    applicant_name: str
    amount: Decimal
    tenure_months: int
    employment_status: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -------------------------
# Create Loan
# -------------------------

@router.post(
    "/",
    response_model=LoanResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_loan(
    loan: LoanCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    new_loan = Loan(
        user_id=current_user.id,
        applicant_name=loan.applicant_name,
        amount=loan.amount,
        tenure_months=loan.tenure_months,
        employment_status=loan.employment_status,
        status="pending",
    )

    db.add(new_loan)
    db.commit()
    db.refresh(new_loan)
    audit_event(
        db,
        LOAN_CREATED,
        user_id=current_user.id,
        loan_id=new_loan.id,
    )
    db.commit()

    return new_loan


# -------------------------
# List Loans
# -------------------------

@router.get(
    "/",
    response_model=list[LoanResponse],
)
def get_loans(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Loan officers can see all loans.
    if current_user.role == "loan_officer":
        return db.query(Loan).all()

    # Customers can only see their own loans.
    return (
        db.query(Loan)
        .filter(Loan.user_id == current_user.id)
        .all()
    )


# -------------------------
# Get Single Loan
# -------------------------

@router.get(
    "/{loan_id}",
    response_model=LoanResponse,
)
def get_loan(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    loan = (
        db.query(Loan)
        .filter(Loan.id == loan_id)
        .first()
    )

    if loan is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found",
        )

    # Customers can only access their own loans.
    if (
        current_user.role != "loan_officer"
        and loan.user_id != current_user.id
    ):
        audit_event(
            db,
            LOAN_ACCESS_DENIED,
            user_id=current_user.id,
            loan_id=loan.id,
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found",
        )

    return loan


# -------------------------
# Update Loan
# -------------------------

@router.patch(
    "/{loan_id}",
    response_model=LoanResponse,
)
def update_loan(
    loan_id: int,
    loan_update: LoanUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    loan = (
        db.query(Loan)
        .filter(Loan.id == loan_id)
        .first()
    )

    if loan is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found",
        )

    # Customers can only update their own loans.
    if (
        current_user.role != "loan_officer"
        and loan.user_id != current_user.id
    ):
        audit_event(
            db,
            LOAN_ACCESS_DENIED,
            user_id=current_user.id,
            loan_id=loan.id,
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found",
        )

    update_data = loan_update.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(loan, field, value)

    db.commit()
    db.refresh(loan)

    return loan