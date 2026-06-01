from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI

from app.database import create_db_and_tables
from app.routers import auth, transactions


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await create_db_and_tables()
    yield


app = FastAPI(
    title="API Bancaria Assincrona",
    description="API RESTful para registro de contas, autenticacao JWT, depositos, saques e extratos.",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(transactions.router)


@app.get("/", tags=["Health"], summary="Verificar status da API")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
