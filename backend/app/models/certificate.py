from sqlalchemy import Column, String, DateTime, Enum
import enum
from sqlalchemy.dialects.postgresql import UUID # Fallback for other DBs
from sqlalchemy import text
import uuid
from ..core.database import Base
from datetime import datetime

class CertStatus(enum.Enum):
    PENDING = "pending"
    VALID = "valid"
    EXPIRED = "expired"
    FAILED = "failed"
    REVOKED = "revoked"

class ChallengeType(enum.Enum):
    HTTP_01 = "http-01"
    DNS_01 = "dns-01"

class Certificate(Base):
    __tablename__ = "certificates"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    domain = Column(String, nullable=False, index=True)
    expiry_date = Column(DateTime, nullable=True)
    challenge_type = Column(Enum(ChallengeType), default=ChallengeType.HTTP_01)
    status = Column(Enum(CertStatus), default=CertStatus.PENDING)
    last_renewal = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
