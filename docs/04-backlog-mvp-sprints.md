# Backlog MVP por Sprint — Economia Total

## Premissas
- Sprint de 2 semanas.
- Time base: 1 PM, 1 Tech Lead, 2 Backend, 1 Frontend, 1 Data/Worker, 1 QA (parcial).
- Meta de go-live: 10 semanas (5 sprints).

---

## Sprint 0 — Fundações e alinhamento
### Objetivos
- Congelar escopo MVP e critérios de aceite.
- Configurar arquitetura base e ambientes.

### Entregas
- Repositório com estrutura modular.
- CI/CD inicial e padrões de qualidade.
- Modelagem inicial de dados e migrações.
- Design system base da web.
- Documento de eventos e telemetria.

### Critérios de pronto
- Deploy de ambiente dev/staging funcional.
- Autenticação básica funcionando.

---

## Sprint 1 — Ingestão + Catálogo mínimo
### Objetivos
- Colocar primeiras fontes no ar e publicar ofertas.

### Entregas
- Source Registry (CRUD admin).
- Conectores v1 (API/feed + scraper simples).
- Pipeline: coleta → parsing → normalização → publicação.
- Tabelas `sources`, `source_runs`, `offers`, `offer_prices`.
- Home com listagem de oportunidades.

### Critérios de pronto
- 10 fontes ativas com monitoramento.
- Atualização recorrente agendada.

---

## Sprint 2 — Busca, deduplicação e histórico
### Objetivos
- Melhorar qualidade de descoberta e confiança.

### Entregas
- Indexação em OpenSearch.
- Busca global + filtros essenciais.
- Deduplicação por fingerprint.
- Histórico de preço simples no detalhe.
- Primeira versão do score de confiança.

### Critérios de pronto
- Resultado de busca < 500ms p95 para consultas comuns.
- Queda perceptível de duplicatas.

---

## Sprint 3 — Alertas e área do assinante
### Objetivos
- Entregar valor recorrente de retenção.

### Entregas
- Criação/gestão de alertas.
- Notification Center (in-app + e-mail).
- Watchlists e favoritos.
- Painel de economia acumulada (estimada).
- Planos Free/Plus com gate básico de funcionalidades.

### Critérios de pronto
- Alertas de preço-alvo funcionando ponta a ponta.
- Usuário consegue salvar e acompanhar itens.

---

## Sprint 4 — Verticais viagens e leilões + monetização
### Objetivos
- Consolidar diferenciais do MVP e receita.

### Entregas
- Módulo travel deals (rotas prioritárias).
- Módulo auctions (imóveis e veículos).
- Tracking afiliado (clique/conversão básica).
- Billing de assinatura (checkout + webhook).
- Admin de revisão manual e blacklist.

### Critérios de pronto
- 20–50 fontes no total.
- Assinatura e afiliado gerando eventos de receita.
- Go-live com checklist de operação e suporte.

---

## Backlog transversal (todos os sprints)
- Observabilidade (logs/métricas/alertas).
- Segurança e LGPD (consentimento, exclusão, auditoria).
- Performance e custo de infraestrutura.
- Testes E2E dos fluxos críticos.

---

## Riscos e mitigação
- **Anti-bot / bloqueio de fonte** → fallback por fonte e monitoramento de quebra.
- **Promoção falsa** → score de confiabilidade + revisão manual.
- **Atraso de atualização** → filas com prioridade e health checks.
- **Dados incompletos** → schema validation + quarentena.

---

## Definition of Done (MVP)
- Usuário cria conta, busca oferta, ativa alerta e recebe notificação.
- Plataforma exibe histórico de preço e score em itens relevantes.
- Admin opera fontes, revisa ofertas e acompanha falhas.
- Receita ativa via assinatura e tracking afiliado.
