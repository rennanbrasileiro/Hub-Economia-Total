# Blueprint de Banco de Dados — Economia Total (MVP)

## 1) Diretrizes
- PostgreSQL como fonte transacional.
- OpenSearch para leitura de busca/filtro.
- Eventos e snapshots de preço para histórico auditável.

---

## 2) Entidades principais
## 2.1 Usuário e assinatura
- `users` (id, nome, email, hash, status, created_at)
- `subscriptions` (id, user_id, plano, status, ciclo, provider, started_at, ends_at)

## 2.2 Fontes e execução de coleta
- `sources` (id, nome, tipo, categoria, metodo, url_base, confiabilidade, status)
- `source_runs` (id, source_id, started_at, finished_at, status, itens_coletados, erros)
- `source_errors` (id, source_id, run_id, codigo, mensagem, payload, created_at)

## 2.3 Catálogo de oportunidades
- `offers` (id, tipo, titulo, descricao_curta, category_id, merchant_id, url, status, expires_at, fingerprint)
- `offer_prices` (id, offer_id, preco_atual, preco_anterior, desconto_pct, frete, moeda, capturado_em)
- `offer_history` (id, offer_id, snapshot_json, score_oportunidade, score_confianca, created_at)

## 2.4 Cupons e cashback
- `coupons` (id, codigo, merchant_id, regra_minima, validade, status)
- `coupon_validations` (id, coupon_id, offer_id, sucesso, motivo, validado_em)
- `cashback_offers` (id, offer_id, parceiro, percentual, teto, regras, validade)

## 2.5 Viagens e leilões
- `travel_deals` (id, origem, destino, ida, volta, companhia, preco, moeda, score, expires_at)
- `auctions` (id, fonte, tipo, edital_url, data_abertura, data_encerramento, status)
- `auction_lots` (id, auction_id, titulo, categoria, localizacao, lance_minimo, avaliacao, desagio_estimado, status)

## 2.6 Taxonomias e atores comerciais
- `categories` (id, nome, parent_id, slug)
- `merchants` (id, nome, dominio, reputacao, status)

## 2.7 Personalização e notificações
- `user_alerts` (id, user_id, tipo, criterio_json, canal, ativo, created_at)
- `user_watchlists` (id, user_id, nome, created_at)
- `watchlist_items` (id, watchlist_id, offer_id, added_at)
- `notifications` (id, user_id, alerta_id, canal, payload, status, enviado_em)

## 2.8 Monetização e governança
- `affiliate_clicks` (id, user_id, offer_id, parceiro, click_id, clicked_at)
- `affiliate_conversions` (id, click_id, valor, comissao, status, convertido_em)
- `admin_reviews` (id, admin_id, offer_id, decisao, motivo, created_at)
- `audit_logs` (id, actor_id, actor_type, acao, entidade, entidade_id, metadata, created_at)

---

## 3) Relacionamentos essenciais
- `users 1:N subscriptions`
- `sources 1:N source_runs`
- `offers 1:N offer_prices`
- `offers 1:N offer_history`
- `offers N:1 merchants`
- `offers N:1 categories`
- `coupons 1:N coupon_validations`
- `auctions 1:N auction_lots`
- `users 1:N user_alerts`
- `users 1:N user_watchlists`
- `user_watchlists 1:N watchlist_items`

---

## 4) Índices recomendados (MVP)
- `offers(fingerprint)` unique parcial por status ativo.
- `offers(expires_at)` para expiração em lote.
- `offer_prices(offer_id, capturado_em desc)`.
- `source_runs(source_id, started_at desc)`.
- `coupon_validations(coupon_id, validado_em desc)`.
- `notifications(user_id, status, enviado_em desc)`.
- `affiliate_clicks(click_id)` unique.

---

## 5) Regras de qualidade de dados
- Normalizar moeda e timezone em UTC.
- Tratar disponibilidade com enum (`in_stock`, `low_stock`, `out_of_stock`, `unknown`).
- Nunca sobrescrever histórico: usar append-only em `offer_history`.
- Registrar “prova de captura” no storage e referenciar no snapshot.

---

## 6) Particionamento e retenção
- Particionar por mês tabelas de alto volume (`offer_history`, `notifications`, `affiliate_clicks`).
- Retenção inicial:
  - logs operacionais detalhados: 90 dias
  - histórico de preços agregado: 24 meses
  - trilha de auditoria: conforme política legal
