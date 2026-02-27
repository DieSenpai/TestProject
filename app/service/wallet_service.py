from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from app.models.wallet import Wallet
from app.schemas.wallet import OPERATION_TYPE


class WalletService:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def getWallet(self, walletUuid, useBlock):
        query = select(Wallet).where(Wallet.uuid == walletUuid)
        if useBlock:
            query.with_for_update()

        result = await self.db.execute(query)
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Wallet not found"
            )
        return result.scalar_one()


    async def getBalance(self, walletUuid):
        wallet = await self.getWallet(walletUuid, False)
        if not wallet:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wallet not found")
        return wallet.balance

    async def createWallet(self) -> Wallet:
        wallet = Wallet()
        self.db.add(wallet)
        await self.db.commit()
        await self.db.refresh(wallet)
        return wallet


    async def processOperation(self, walletUuid, operationType, amount):
        async with self.db.begin():
            wallet = await self.getWallet(walletUuid, True)

            if operationType == OPERATION_TYPE.DEPOSIT:
                wallet.balance += amount
            elif operationType == OPERATION_TYPE.WITHDRAW:
                if wallet.balance < amount:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Insufficient funds"
                    )
                wallet.balance -= amount

            await self.db.flush()
            await self.db.refresh(wallet)
            return wallet