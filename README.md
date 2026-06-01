# API Bancaria FastAPI

API RESTful assíncrona para contas bancarias com autenticação JWT, depósitos, saques e extrato.

## Como rodar

```bash
poetry install
poetry run uvicorn main:app --reload
```

A documentação interativa fica em `http://127.0.0.1:8000/docs`.

## Fluxo básico

1. Crie uma conta em `POST /register`.
2. Obtenha o token em `POST /token` usando formulário OAuth2.
3. Use o token Bearer para acessar:
   - `POST /transactions/deposit`
   - `POST /transactions/withdraw`
   - `GET /account/statement`

## Configuração opcional

Crie um arquivo `.env` para sobrescrever configurações:

```env
DATABASE_URL=sqlite+aiosqlite:///./bank.db
SECRET_KEY=troque-esta-chave
ACCESS_TOKEN_EXPIRE_MINUTES=30
```
