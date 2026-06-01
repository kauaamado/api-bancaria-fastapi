from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=80, description="Nome de usuario unico.")
    password: str = Field(..., min_length=6, description="Senha da conta bancaria.")


class UserResponse(BaseModel):
    id: int = Field(..., description="Identificador da conta.")
    username: str = Field(..., description="Nome de usuario da conta.")
    balance: float = Field(..., ge=0, description="Saldo atual da conta.")

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str = Field(..., description="Token JWT para autenticar chamadas protegidas.")
    token_type: str = Field(default="bearer", description="Tipo do token retornado.")


class TransactionCreate(BaseModel):
    amount: float = Field(..., gt=0, description="Valor positivo da transacao.")


class TransactionResponse(BaseModel):
    id: int = Field(..., description="Identificador da transacao.")
    type: str = Field(..., description="Tipo da transacao: deposit ou withdraw.")
    amount: float = Field(..., gt=0, description="Valor movimentado.")
    created_at: datetime = Field(..., description="Data e hora de criacao da transacao.")
    current_balance: float = Field(..., ge=0, description="Saldo da conta apos a transacao.")

    model_config = ConfigDict(from_attributes=True)


class StatementResponse(BaseModel):
    balance: float = Field(..., ge=0, description="Saldo atual da conta.")
    transactions: list[TransactionResponse] = Field(
        default_factory=list,
        description="Transacoes ordenadas da mais recente para a mais antiga.",
    )
