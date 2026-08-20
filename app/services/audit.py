from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


USER_REGISTERED = "USER_REGISTERED"
LOGIN_SUCCESS = "LOGIN_SUCCESS"
LOGIN_FAILURE = "LOGIN_FAILURE"
LOAN_CREATED = "LOAN_CREATED"
LOAN_ACCESS_DENIED = "LOAN_ACCESS_DENIED"
LOAN_APPROVED = "LOAN_APPROVED"
LOAN_REJECTED = "LOAN_REJECTED"


def audit_event(
    db: Session,
    event_type: str,
    user_id: int | None = None,
    loan_id: int | None = None,
    details: str | None = None,
):
    log = AuditLog(
        event_type=event_type,
        user_id=user_id,
        loan_id=loan_id,
        details=details,
    )

    db.add(log)