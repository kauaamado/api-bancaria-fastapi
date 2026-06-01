# Plano de Desenvolvimento: API Bancária Assíncrona com FastAPI

Este documento serve como um guia passo a passo para o agente da IDE desenvolver o desafio "API Bancária Assíncrona com FastAPI". O objetivo é criar uma API RESTful para gerenciar depósitos, saques e extratos, utilizando autenticação JWT e operações assíncronas.

## 📦 Fase 1: Configuração do Projeto e Dependências

1. **Inicializar o ambiente:**
   - Criar um ambiente virtual (`python -m venv venv`) e ativá-lo.
2. **Instalar dependências essenciais:**
   - `fastapi`: Framework web.
   - `uvicorn[standard]`: Servidor ASGI.
   - `sqlalchemy[asyncio]`: ORM para banco de dados assíncrono.
   - `aiosqlite`: Driver assíncrono para SQLite (ideal para desenvolvimento/testes rápidos).
   - `pydantic`, `pydantic-settings`: Para validação de dados e configurações.
   - `python-jose[cryptography]`: Para geração e validação de tokens JWT.
   - `passlib[bcrypt]`: Para hash de senhas de usuários.
   - `python-multipart`: Para lidar com formulários de login (OAuth2).

## 🗄️ Fase 2: Modelagem de Dados e Banco de Dados

1. **Configuração do Banco de Dados (Database Setup):**
   - Configurar o SQLAlchemy com `create_async_engine` e `AsyncSession`.
   - Criar o `Base` declarativo.
2. **Modelos SQLAlchemy (Models):**
   - **`Account` (Conta Corrente / Usuário):**
     - `id` (Integer, Primary Key)
     - `username` (String, Unique)
     - `hashed_password` (String)
     - `balance` (Float, default=0.0)
   - **`Transaction` (Transação):**
     - `id` (Integer, Primary Key)
     - `account_id` (Integer, ForeignKey para `Account.id`)
     - `type` (String: 'deposit' ou 'withdraw')
     - `amount` (Float)
     - `created_at` (DateTime, default=datetime.utcnow)
3. **Schemas Pydantic:**
   - `UserCreate` (username, password)
   - `UserResponse` (id, username, balance)
   - `Token` (access_token, token_type)
   - `TransactionCreate` (amount)
   - `TransactionResponse` (id, type, amount, created_at)

## 🔐 Fase 3: Autenticação e Segurança (JWT)

1. **Utilitários de Segurança:**
   - Configurar o contexto do `passlib` para verificar e gerar hashes de senhas.
   - Criar função `create_access_token` usando `python-jose` (definir `SECRET_KEY`, `ALGORITHM` e tempo de expiração).
2. **Dependência de Autenticação (`get_current_user`):**
   - Utilizar `OAuth2PasswordBearer`.
   - Criar uma função assíncrona que decodifica o token JWT, busca o `username` no banco e retorna o objeto `Account` atual. Se o token for inválido, lançar `HTTPException` (401).
3. **Endpoint de Login:**
   - `POST /token`: Recebe `OAuth2PasswordRequestForm`, verifica as credenciais e retorna o token JWT.
   - *(Opcional mas recomendado)* `POST /register`: Para criar um usuário/conta inicial para testar a API.

## ⚙️ Fase 4: Endpoints de Transações (Regras de Negócio)

*Todos os endpoints abaixo devem ser protegidos exigindo o usuário autenticado (`Depends(get_current_user)`).*

1. **Depósito (`POST /transactions/deposit`):**
   - **Validação:** Garantir que `amount > 0` (não permitir valores negativos ou zero). Lançar HTTP 400 caso contrário.
   - **Ação:** Adicionar o valor ao `balance` da conta do usuário logado.
   - **Registro:** Criar um registro na tabela `Transaction` com tipo 'deposit'.
   - **Retorno:** Retornar os detalhes da transação e o novo saldo.

2. **Saque (`POST /transactions/withdraw`):**
   - **Validação 1:** Garantir que `amount > 0`.
   - **Validação 2:** Verificar se o usuário possui saldo suficiente (`account.balance >= amount`). Lançar HTTP 400 se não houver saldo.
   - **Ação:** Subtrair o valor do `balance` da conta.
   - **Registro:** Criar um registro na tabela `Transaction` com tipo 'withdraw'.
   - **Retorno:** Retornar os detalhes da transação e o novo saldo.

3. **Extrato (`GET /account/statement`):**
   - **Ação:** Buscar todas as `Transactions` onde `account_id` seja igual ao ID do usuário autenticado.
   - **Retorno:** Retornar uma lista de transações ordenadas por data (mais recentes primeiro) e o saldo atual da conta.

## 📝 Fase 5: Documentação OpenAPI

1. Adicionar tags (`tags=['Transactions']`, `tags=['Auth']`) nos roteadores.
2. Adicionar `summary` e `description` claros em cada endpoint detalhando o que ele faz.
3. Garantir que os Schemas Pydantic tenham descrições adequadas para aparecerem corretamente na interface do Swagger UI (`/docs`).

## 🚀 Checklist para o Agente (Entrega Rápida - 20 min)
- [ ] Criar arquivo `main.py` com a instância FastAPI.
- [ ] Implementar SQLite em memória ou arquivo local com SQLAlchemy Async.
- [ ] Criar os modelos `Account` e `Transaction`.
- [ ] Implementar a rota `/token` de login e a dependência de autenticação.
- [ ] Implementar `POST /transactions/deposit` (com validação > 0).
- [ ] Implementar `POST /transactions/withdraw` (com validação > 0 e saldo suficiente).
- [ ] Implementar `GET /account/statement` (lista de transações).
- [ ] Testar a aplicação rodando `uvicorn main:app --reload`.
