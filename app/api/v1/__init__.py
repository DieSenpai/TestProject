from fastapi import APIRouter

from app.api.v1.endpoints import wallet_api

router = APIRouter()
router.include_router(wallet_api.router, tags=['wallets'])