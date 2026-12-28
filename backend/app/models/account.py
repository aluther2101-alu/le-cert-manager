from sqlalchemy import Column, String, DateTime
import uuid
from datetime import datetime
from ..core.database import Base

class AcmeAccount(Base):
    __tablename__ = "acme_accounts"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, nullable=False, unique=True)
    account_id = Column(String, nullable=True) # The ID returned by Let's Encrypt
    registered_at = Column(DateTime, default=datetime.utcnow)
