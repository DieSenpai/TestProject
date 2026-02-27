from sqlalchemy import Column, Numeric, Integer
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base


class Wallet(Base):
    __tablename__ = "wallets"

    id: int = Column(Integer, primary_key=True, index=True)
    uuid: UUID = Column(UUID(as_uuid=True), default=uuid.uuid4(), unique=True, nullable=False, index=True)
    balance: Numeric = Column(Numeric(10, 2), default=0.00, nullable=False)
