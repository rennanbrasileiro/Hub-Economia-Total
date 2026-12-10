# Economia Total — MVP executável (API + Dashboard)

Este projeto entrega uma base funcional para validar **agora** os principais requisitos do hub de economia:

- autenticação (user/admin)
- registro e ingestão de fontes
- ofertas com deduplicação e score de oportunidade
- histórico de preço
- validação de cupom
- alertas e notificações
- watchlist
- viagens e leilões
- tracking afiliado
- assinatura por plano
- analytics resumido

## Stack

- FastAPI
- SQLModel + SQLite
- Jinja2 (dashboard web)
- Pytest (testes de fluxo)

## Como rodar

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Acesse:
- Swagger: `http://127.0.0.1:8000/docs`
- Dashboard: `http://127.0.0.1:8000/`

## Provisionamento local do administrador

Não existe mais administrador com senha padrão na inicialização. Antes de iniciar o serviço, no diretório do projeto e com o servidor parado, execute `python -m app.admin`. Informe um email válido de administrador, uma senha exclusiva de 16 a 200 caracteres e confirme o procedimento. A ferramenta cria uma nova conta administrativa ou redefine uma conta administrativa existente, revogando suas sessões. Não promove contas comuns. O antigo email de demonstração `.local` não é um email válido para login; mantenha essa conta bloqueada e provisione outro email válido. Faça backup local antes de operar em uma base existente; revise administradores e sessões legadas antes de qualquer exposição.

## Endpoints principais

### Públicos
- `GET /health`
- `GET /offers`
- `GET /offers/{offer_id}`
- `GET /travel/deals`
- `GET /auctions/lots`
- `GET /analytics/summary`

### Auth
- `POST /auth/register`
- `POST /auth/login`

### Usuário autenticado
- `POST /alerts`
- `GET /alerts/me`
- `GET /notifications/me`
- `POST /watchlist/{offer_id}`
- `GET /watchlist/me`
- `POST /affiliate/click/{offer_id}`
- `POST /billing/subscribe`

### Admin
- `GET /sources`
- `POST /sources`
- `POST /offers`
- `POST /admin/ingestion/run`
- `POST /admin/offers/expire`
- `POST /alerts/run`

## Testes

```bash
pytest -q
```

> Se o ambiente bloquear download de dependências (proxy/rede), rode os testes em um ambiente com acesso ao PyPI.

## Segurança do piloto local

Cadastro público aceita somente contas comuns. Novos hashes usam PBKDF2-HMAC-SHA256 com salt aleatório e 600.000 iterações, sem dependência adicional. Após autenticação válida, hashes SHA-256 legados são atualizados; o antigo hash da senha administrativa pública bloqueia login e sessões antigas dessa conta, sem exclusão de dados. A redefinição explícita revoga tokens. Referência: [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html). **Não exponha este MVP na internet** antes de revisar todas as contas administrativas existentes, credenciais legadas, expiração de tokens, limitação de tentativas, dados de demonstração e autorização integral. Não executar provisionamento em base real sem autorização e backup.
