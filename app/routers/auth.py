from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_account_by_username
from app.models import Account
from app.schemas import Token, UserCreate, UserResponse
from app.security import create_access_token, get_password_hash, verify_password


router = APIRouter(tags=["Auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Criar conta",
    description="Cria uma conta bancaria com usuario unico, senha protegida por hash e saldo inicial zero.",
)
async def register_user(user: UserCreate, db: AsyncSession = Depends(get_db)) -> Account:
    account = Account(
        username=user.username,
        hashed_password=get_password_hash(user.password),
        balance=0.0,
    )
    db.add(account)

    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Nome de usuario ja cadastrado.",
        ) from exc

    await db.refresh(account)
    return account


@router.post(
    "/token",
    response_model=Token,
    summary="Autenticar usuario",
    description="Valida usuario e senha enviados como formulario OAuth2 e retorna um token JWT.",
)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> Token:
    account = await get_account_by_username(db, form_data.username)
    if account is None or not verify_password(form_data.password, account.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario ou senha invalidos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(subject=account.username)
    return Token(access_token=access_token, token_type="bearer")
