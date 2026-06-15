# PRD Funcional — Economia Total (MVP)

## 1) Resumo executivo
**Produto:** plataforma SaaS por assinatura para descobrir, validar e monitorar oportunidades reais de economia (cupons, promoções, viagens e leilões) com inteligência de preço e alertas personalizados.

**Problema central:** usuários perdem tempo em múltiplas fontes e não conseguem validar se uma oferta é realmente vantajosa.

**Objetivo do MVP:** provar valor recorrente com economia mensurável por usuário e retenção de assinantes.

---

## 2) Objetivos e não objetivos
### Objetivos (MVP)
- Agregar e padronizar oportunidades de 4 verticais prioritárias:
  1. Cupons e promoções de varejo
  2. Comparação de preço e histórico
  3. Passagens/hospedagem
  4. Leilões de imóveis e veículos
- Exibir score de oportunidade e selos de confiança.
- Permitir alertas por preço-alvo, categoria e palavras-chave.
- Oferecer área do assinante com economia acumulada e watchlists.
- Viabilizar monetização inicial por assinatura + afiliados.

### Não objetivos (fora do MVP)
- Marketplace interno de compra e venda.
- Comunidade aberta com UGC irrestrito.
- IA avançada generativa em tempo real para todos os fluxos.
- White-label completo.

---

## 3) Personas
1. **Consumidor econômico**: busca reduzir gastos no dia a dia.
2. **Caçador de oportunidades**: quer alertas rápidos e ofertas raras.
3. **Revendedor/arbitrador**: procura preço abaixo de mercado para revenda.
4. **Investidor oportunístico**: monitora leilões e deságio.

---

## 4) Proposta de valor
> “Pague pouco por mês para economizar muito mais com oportunidades filtradas, comparadas e monitoradas em tempo real.”

Diferenciais:
- Curadoria e deduplicação forte.
- Comparação histórica e multi-fonte.
- Score de oportunidade com explicabilidade.
- Prova de captura + confiabilidade da fonte/cupom.

---

## 5) Funcionalidades do MVP
## 5.1 Descoberta e busca
- Home com: melhores do dia, cupons validados, viagens em queda e leilões em destaque.
- Busca global por intenção (texto livre).
- Filtros por categoria, faixa de preço, desconto, loja, região, validade, cashback e score.

## 5.2 Página da oportunidade
- Preço atual, preço anterior, desconto e custo total (com frete quando disponível).
- Histórico de preço (curva simples).
- Comparação com concorrentes.
- Selos (ex.: “melhor preço em 90 dias”, “cupom expirando”).
- Ações: favoritar, criar alerta, abrir link afiliado.

## 5.3 Área do assinante
- Alertas ativos.
- Watchlists.
- Economia acumulada estimada.
- Histórico de cliques/conversões (quando rastreável).

## 5.4 Alertas
- Regras por preço-alvo, categoria, loja, rota de viagem, cidade/leilão.
- Canais MVP: e-mail e in-app (push web opcional).
- Frequência: tempo real para gatilhos críticos + digest diário.

## 5.5 Admin/curadoria
- Cadastro de fontes e frequência de coleta.
- Monitoramento de sucesso/erro por fonte.
- Revisão manual de ofertas suspeitas.
- Blacklist/whitelist de domínios e termos.

---

## 6) Regras de negócio críticas
- **Deduplicação:** impedir múltiplas ofertas equivalentes por fingerprint.
- **Expiração:** despublicar automaticamente itens vencidos/sem estoque.
- **Confiabilidade:** score de fonte e score de cupom com base em sucesso histórico.
- **Transparência:** itens patrocinados com selo explícito.
- **Compliance:** consentimento de alertas, LGPD e exclusão de conta.

---

## 7) Jornada principal
1. Usuário entra na home ou busca termo.
2. Filtra resultados e abre uma oportunidade.
3. Vê score + histórico + comparação.
4. Clica no link da oferta (afiliado quando aplicável).
5. Cria alerta/favorita.
6. Retorna por notificação para novas oportunidades.

---

## 8) Plano de monetização (MVP)
- **Free:** acesso limitado + atraso em alertas.
- **Plus:** alertas mais rápidos, histórico ampliado, filtros premium.
- **Pro:** monitoramento avançado, mais watchlists, acesso antecipado a oportunidades raras.
- Receita complementar por afiliados e destaque patrocinado identificado.

---

## 9) Métricas de sucesso
### North Star
- **Economia média mensal por assinante ativo.**

### Métricas primárias
- Ativação (primeiro alerta criado em até D+1).
- Retenção D30 de assinantes.
- CTR em oportunidades.
- Conversão afiliada.
- MRR e churn.

### Métricas operacionais
- Oportunidades capturadas/dia.
- Taxa de oportunidades válidas.
- Taxa de cupom válido.
- Latência média entre captura e publicação.

---

## 10) Critérios de aceite do MVP
- Ingestão ativa de 20–50 fontes com monitoramento.
- Busca global com filtros essenciais.
- Score de oportunidade exibido no item.
- Alertas por preço-alvo funcionando em produção.
- Painel admin básico para curadoria.
- Assinatura e tracking afiliado operacionais.
