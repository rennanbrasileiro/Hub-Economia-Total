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

## Usuário admin seed

- Email: `admin@economiatotal.local`
- Senha: `admin123`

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

Cadastro público aceita somente contas comuns. O administrador inicial e os dados seed são exclusivos de demonstração local. **Não exponha este MVP na internet** antes de eliminar credencial inicial fixa, migrar armazenamento de senhas para algoritmo adequado com salt, revisar contas já existentes e validar autorização integral. A correção do cadastro não resolve esses riscos restantes.
