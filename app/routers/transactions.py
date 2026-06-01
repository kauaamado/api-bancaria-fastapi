from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Account, Transaction
from app.schemas import StatementResponse, TransactionCreate, TransactionResponse


router = APIRouter(tags=["Transactions"])


def _transaction_response(transaction: Transaction, current_balance: float) -> TransactionResponse:
    return TransactionResponse(
        id=transaction.id,
        type=transaction.type,
        amount=transaction.amount,
        created_at=transaction.created_at,
        current_balance=current_balance,
    )


@router.post(
    "/transactions/deposit",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Realizar deposito",
    description="Adiciona um valor positivo ao saldo da conta autenticada e registra a transacao.",
)
async def deposit(
    transaction_data: TransactionCreate,
    current_user: Account = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TransactionResponse:
    current_user.balance += transaction_data.amount
    transaction = Transaction(
        account_id=current_user.id,
        type="deposit",
        amount=transaction_data.amount,
    )
    db.add(transaction)
    await db.commit()
    await db.refresh(transaction)
    await db.refresh(current_user)

    return _transaction_response(transaction, current_user.balance)


@router.post(
    "/transactions/withdraw",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Realizar saque",
    description="Subtrai um valor positivo do saldo da conta autenticada quando houver saldo suficiente.",
)
async def withdraw(
    transaction_data: TransactionCreate,
    current_user: Account = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TransactionResponse:
    if current_user.balance < transaction_data.amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Saldo insuficiente.",
        )

    current_user.balance -= transaction_data.amount
    transaction = Transaction(
        account_id=current_user.id,
        type="withdraw",
        amount=transaction_data.amount,
    )
    db.add(transaction)
    await db.commit()
    await db.refresh(transaction)
    await db.refresh(current_user)

    return _transaction_response(transaction, current_user.balance)


@router.get(
    "/account/statement",
    response_model=StatementResponse,
    summary="Consultar extrato",
    description="Retorna o saldo atual e as transacoes da conta autenticada, da mais recente para a mais antiga.",
)
async def get_statement(
    current_user: Account = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> StatementResponse:
    result = await db.execute(
        select(Transaction)
        .where(Transaction.account_id == current_user.id)
        .order_by(Transaction.created_at.desc(), Transaction.id.desc())
    )
    transactions = result.scalars().all()

    return StatementResponse(
        balance=current_user.balance,
        transactions=[
            _transaction_response(transaction, current_user.balance)
            for transaction in transactions
        ],
    )
