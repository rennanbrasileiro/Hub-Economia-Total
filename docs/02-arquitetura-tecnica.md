# Arquitetura Técnica Detalhada — Economia Total

## 1) Princípios
- Começar com **monólito modular** para velocidade.
- Separar coleta/inteligência em **workers assíncronos**.
- Projetar desde o início para observabilidade e compliance.

---

## 2) Stack proposta
- **Web:** Next.js + TypeScript.
- **API Core:** NestJS + TypeScript.
- **Workers:** Python (Playwright + parsers).
- **Banco transacional:** PostgreSQL.
- **Busca:** OpenSearch.
- **Fila/cache:** Redis + BullMQ.
- **Storage evidências:** S3 compatível.
- **Auth:** Auth.js/Clerk/Supabase Auth.
- **Billing:** Stripe (+ gateway local futuro).

---

## 3) Visão em camadas
1. **Coleta**: conectores por tipo de fonte (API/feed/crawler/scraper/import).
2. **Processamento**: parsing, normalização, deduplicação, enrichment e scoring.
3. **Dados**: PostgreSQL + OpenSearch + objetos S3.
4. **API/BFF**: endpoints para web/app/admin.
5. **Experiência**: web pública, área assinante e admin.
6. **Observabilidade/Governança**: logs, métricas, auditoria, rate limit e segurança.

---

## 4) Domínios e módulos
- **Source Registry**: cadastro, frequência, método de coleta e confiabilidade.
- **Offer Engine**: ciclo de vida da oferta (create/update/expire/dedupe).
- **Coupon Engine**: validação, sucesso histórico e confiabilidade.
- **Price Intelligence**: histórico, benchmark e anomalias.
- **Travel Intelligence**: rotas, flexibilidade e alerta de variação.
- **Auction Intelligence**: editais, lotes e deságio estimado.
- **Notification Center**: alertas in-app/e-mail.
- **Affiliate & Billing**: tracking, assinaturas e receita.
- **Admin & Curation**: revisão, blacklist e campanhas patrocinadas.

---

## 5) Pipeline de ingestão
1. Descoberta da fonte.
2. Coleta bruta.
3. Parsing/extração de campos.
4. Normalização de schema.
5. Deduplicação por fingerprint.
6. Enriquecimento (categoria, merchant, geolocalização quando aplicável).
7. Cálculo de scores (oportunidade + confiança).
8. Indexação em busca/publicação.
9. Disparo de alertas elegíveis.
10. Rechecagem periódica/expiração.

---

## 6) Contrato de dados mínimo da oportunidade
- tipo, título, categoria/subcategoria
- merchant/origem, url
- preço atual/anterior, desconto, moeda
- frete, localização
- captura em timestamp UTC
- validade/expiração
- disponibilidade/estoque
- regras, cupom/cashback
- tags
- score de confiança
- score de oportunidade
- fingerprint de dedupe

---

## 7) Scoring (v1)
`score_oportunidade = w1*desconto_real + w2*historico + w3*concorrencia + w4*relevancia_usuario + w5*raridade - w6*risco_expiracao - w7*custo_frete`

### Selos derivados
- Oferta forte
- Melhor preço em 30/90 dias
- Oportunidade rara
- Cupom expirando
- Frete estraga a oferta
- Preço suspeito (revisão)

---

## 8) APIs (MVP)
- `POST /auth/*`
- `GET /offers` + filtros avançados
- `GET /offers/:id`
- `GET /offers/:id/history`
- `POST /alerts`
- `GET /watchlists`
- `POST /coupons/validate`
- `GET /travel/deals`
- `GET /auctions/lots`
- `POST /affiliate/click`
- `POST /billing/subscribe`
- `GET /admin/sources` e `POST /admin/review`

---

## 9) Segurança e compliance
- RBAC (user/admin/curator).
- Criptografia em trânsito e em repouso.
- Trilha de auditoria para ações críticas.
- Consentimento explícito de notificações.
- Rotina de exclusão/anonimização para LGPD.

---

## 10) Observabilidade e SRE
- Logs estruturados com correlation-id.
- Métricas: ingestão, sucesso por fonte, latência de publicação, erro de scraper.
- Alertas operacionais por falha de fonte e fila congestionada.
- Feature flags para liberar verticais gradualmente.

---

## 11) Estratégia de evolução
- Fase 1: monólito modular + workers.
- Fase 2: extrair serviços de alto volume (ingestão/scoring/notificações).
- Fase 3: event streaming e escalabilidade por domínio.
