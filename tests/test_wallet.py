import pytest
from httpx import AsyncClient
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, AsyncSession
from app.service.wallet_service import WalletService

from app.schemas.wallet import OPERATION_TYPE


@pytest.mark.asyncio
async def test_rootEndpoint(client: AsyncClient):
    response = await client.get("/")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_createWallet(client: AsyncClient):
    response = await client.post("/api/v1/wallets/")
    assert response.status_code == 201
    data = response.json()
    assert "uuid" in data
    assert data["balance"] == "0.0"

    try:
        UUID(data["uuid"])
    except ValueError:
        pytest.fail("Invalid UUID format")


@pytest.mark.asyncio
async def test_getWalletBalance(client: AsyncClient, testWallet: str):
    response = await client.get(f"/api/v1/wallets/{testWallet}")
    assert response.status_code == 200
    data = response.json()
    assert data["uuid"] == testWallet
    assert data["balance"] == "0.00"


@pytest.mark.asyncio
async def test_depositOperation(client: AsyncClient, testWallet: str):
    operation_data = {
        "operationType": OPERATION_TYPE.DEPOSIT,
        "amount": 100.50
    }
    response = await client.post(
        f"/api/v1/wallets/{testWallet}/operation",
        json=operation_data
    )
    assert response.status_code == 200
    data = response.json()
    assert data["uuid"] == testWallet
    assert data["balance"] == "100.50"


@pytest.mark.asyncio
async def test_withdrawOperation(client: AsyncClient, testWallet: str):
    await client.post(
        f"/api/v1/wallets/{testWallet}/operation",
        json={"operationType": OPERATION_TYPE.DEPOSIT, "amount": 200}
    )

    operation_data = {
        "operationType": OPERATION_TYPE.WITHDRAW,
        "amount": 50
    }
    response = await client.post(
        f"/api/v1/wallets/{testWallet}/operation",
        json=operation_data
    )
    assert response.status_code == 200
    data = response.json()
    assert data["uuid"] == testWallet
    assert data["balance"] == "150.00"


@pytest.mark.asyncio
async def test_insufficientFunds(client: AsyncClient, testWallet: str):
    operation_data = {
        "operationType": OPERATION_TYPE.WITHDRAW,
        "amount": 100
    }
    response = await client.post(
        f"/api/v1/wallets/{testWallet}/operation",
        json=operation_data
    )
    assert response.status_code == 400
    error_detail = response.json()["detail"]
    assert "Insufficient funds" in error_detail


@pytest.mark.asyncio
async def test_invalidOperationAmount(client: AsyncClient, testWallet: str):
    # Пытаемся внести отрицательную сумму
    operation_data = {
        "operationType": OPERATION_TYPE.DEPOSIT,
        "amount": -100
    }
    response = await client.post(
        f"/api/v1/wallets/{testWallet}/operation",
        json=operation_data
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_walletNotFound(client: AsyncClient):
    fake_uuid = "9c0ba853-1234-1234-1234-6f5b41e6a642"
    operationData = {
        "operationType": OPERATION_TYPE.DEPOSIT,
        "amount": 100
    }
    response = await client.post(
        f"/api/v1/wallets/{fake_uuid}/operation",
        json=operationData
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Wallet not found"


@pytest.mark.asyncio
async def test_concurrentOperations(client: AsyncClient, test_engine: AsyncEngine, testWallet: str):
    import asyncio

    await client.post(
        f"/api/v1/wallets/{testWallet}/operation",
        json={"operationType": OPERATION_TYPE.DEPOSIT, "amount": 1000}
    )

    async_session = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False
    )

    async def processOperation(walletId, operationType, amount):
        db = async_session()
        service = WalletService(db)
        await service.processOperation(walletId, operationType, amount)
        await db.close()

    tasks = [
        processOperation(testWallet, OPERATION_TYPE.WITHDRAW, 100) for _ in range(5)
    ] + [
        processOperation(testWallet, OPERATION_TYPE.DEPOSIT, 50) for _ in range(5)
    ]

    await asyncio.gather(*tasks)

    response = await client.get(f"/api/v1/wallets/{testWallet}")
    finalBalance = response.json()["balance"]
    # 1000 - 5*100 + 5*50 = 1000 - 500 + 250 = 750
    assert finalBalance == "750.00"


@pytest.mark.asyncio
async def test_multipleWallets(client: AsyncClient):
    # Создаем два кошелька
    wallet1 = await client.post("/api/v1/wallets/")
    wallet2 = await client.post("/api/v1/wallets/")

    assert wallet1.status_code == 201
    assert wallet2.status_code == 201

    wallet1_uuid = wallet1.json()["uuid"]
    wallet2_uuid = wallet2.json()["uuid"]

    # Операции с первым кошельком
    await client.post(
        f"/api/v1/wallets/{wallet1_uuid}/operation",
        json={"operationType": OPERATION_TYPE.DEPOSIT, "amount": 500}
    )

    # Операции со вторым кошельком
    await client.post(
        f"/api/v1/wallets/{wallet2_uuid}/operation",
        json={"operationType": OPERATION_TYPE.DEPOSIT, "amount": 300}
    )

    # Проверяем балансы
    resp1 = await client.get(f"/api/v1/wallets/{wallet1_uuid}")
    resp2 = await client.get(f"/api/v1/wallets/{wallet2_uuid}")

    assert resp1.json()["balance"] == "500.00"
    assert resp2.json()["balance"] == "300.00"