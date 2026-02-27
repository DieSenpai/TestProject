from decimal import Decimal
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class OPERATION_TYPE(str, Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAW = "WITHDRAW"


class WalletResponse(BaseModel):
    uuid: UUID
    balance: Decimal

    model_config = ConfigDict(from_attributes=True)


class OperationRequest(BaseModel):
    operationType: OPERATION_TYPE
    amount: Decimal = Field(gt=0, description="Amount must be greater than 0")

    model_config = ConfigDict(from_attributes=True)
