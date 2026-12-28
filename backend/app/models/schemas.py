from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum

class ChallengeTypeEnum(str, Enum):
    HTTP_01 = "http-01"
    DNS_01 = "dns-01"

class CertStatusEnum(str, Enum):
    PENDING = "pending"
    VALID = "valid"
    EXPIRED = "expired"
    FAILED = "failed"

class CertificateBase(BaseModel):
    domain: str
    challenge_type: ChallengeTypeEnum = ChallengeTypeEnum.HTTP_01

class CertificateCreate(CertificateBase):
    email: EmailStr

class CertificateRead(CertificateBase):
    id: str
    expiry_date: Optional[datetime] = None
    status: CertStatusEnum
    last_renewal: datetime

    class Config:
        from_attributes = True

class CertResponse(BaseModel):
    success: bool
    message: str
    data: Optional[CertificateRead] = None
