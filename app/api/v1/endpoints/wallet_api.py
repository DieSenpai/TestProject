from fastapi import APIRouter, Depends
from starlette import status

from app.core.database import get_db
from app.schemas.wallet import WalletResponse, OperationRequest
from app.service.wallet_service import WalletService

router = APIRouter()

@router.get('/wallets/{walletUuid}', response_model=WalletResponse)
async def getWalletBalance(walletUuid, db = Depends(get_db)):
    service = WalletService(db)
    return await service.getWallet(walletUuid, False)

@router.post('/wallets/', response_model=WalletResponse, status_code=status.HTTP_201_CREATED)
async def createWallet(db = Depends(get_db)):
    service = WalletService(db)
    return await service.createWallet()

@router.post('/wallets/{walletUuid}/operation', response_model=WalletResponse)
async def processOperation(walletUuid, operationRequest: OperationRequest, db = Depends(get_db)):
    service = WalletService(db)
    return await service.processOperation(walletUuid, operationRequest.operationType, operationRequest.amount)

