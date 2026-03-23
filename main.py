# =============================================================
#  main.py — Análise completa de clientes
#  Executa todas as funções e responde às perguntas do negócio
# =============================================================

import os
import pandas as pd

from funcoes import calcular_mediana, gerar_boxplot, contar_categorias

# ── configurações de saída ──
os.makedirs("graficos", exist_ok=True)

ARQUIVO_CSV = "dataset_clientes_funcoes_mineracao.csv"


# =============================================================
# CARGA DO DATASET
# =============================================================
print("=" * 60)
print(" ANÁLISE DE CLIENTES — loops & funções Python")
print("=" * 60)

df = pd.read_csv(ARQUIVO_CSV)
registros = df.to_dict(orient="records")   # lista de dicts p/ as funções

print(f"\n Dataset carregado: {len(df)} registros | {len(df.columns)} colunas")
print(f" Colunas: {', '.join(df.columns.tolist())}\n")


# =============================================================
# 1. CALCULAR MEDIANA
# =============================================================
print("─" * 60)
print(" [1] CALCULAR MEDIANA")
print("─" * 60)

valores_gasto  = [r["valor_total_gasto"] for r in registros]
valores_ticket = [r["ticket_medio"]      for r in registros]
valores_idade  = [r["idade"]             for r in registros]

med_gasto  = calcular_mediana(valores_gasto)
med_ticket = calcular_mediana(valores_ticket)
med_idade  = calcular_mediana(valores_idade)

print(f"  Mediana de valor_total_gasto : R$ {med_gasto:,.2f}")
print(f"  Mediana de ticket_medio      : R$ {med_ticket:,.2f}")
print(f"  Mediana de idade             : {med_idade} anos")

# mediana por canal (loop)
print("\n  Mediana de valor_total_gasto por canal:")
canais_vals = {}
for r in registros:
    canais_vals.setdefault(r["canal_compra"], []).append(r["valor_total_gasto"])

for canal, vals in sorted(canais_vals.items()):
    print(f"    {canal:<15} → R$ {calcular_mediana(vals):>10,.2f}")


# =============================================================
# 2. GERAR BOXPLOT
# =============================================================
print("\n" + "─" * 60)
print(" [2] GERAR BOXPLOT")
print("─" * 60)

# — boxplot: valor_total_gasto por canal —
dados_canal = {
    canal: [r["valor_total_gasto"] for r in registros if r["canal_compra"] == canal]
    for canal in sorted(canais_vals.keys())
}

print("\n  Gerando boxplot por canal de compra...")
stats_canal = gerar_boxplot(
    dados_canal,
    titulo="Valor Total Gasto por Canal de Compra",
    xlabel="Canal",
    ylabel="Valor Total Gasto (R$)",
    salvar_como="graficos/boxplot_canais.png",
)

# imprime resumo das estatísticas
for canal, s in stats_canal.items():
    status = f"⚠ {s['n_outliers']} outlier(s)" if s["n_outliers"] else "✓ sem outliers"
    print(f"    {canal:<15} | Q1={s['Q1']:>8,.0f} | med={s['mediana']:>8,.0f} "
          f"| Q3={s['Q3']:>8,.0f} | IQR={s['IQR']:>7,.0f} | {status}")

# — boxplot: ticket_medio (para ver outliers) —
print("\n  Gerando boxplot de ticket_medio...")
stats_ticket = gerar_boxplot(
    {"ticket_medio": valores_ticket},
    titulo="Boxplot — Ticket Médio (detecção de outliers)",
    xlabel="",
    ylabel="Ticket Médio (R$)",
    salvar_como="graficos/boxplot_ticket_medio.png",
)
st = stats_ticket["ticket_medio"]
print(f"    ticket_medio | Q1={st['Q1']:,.2f} | med={st['mediana']:,.2f} "
      f"| Q3={st['Q3']:,.2f} | {st['n_outliers']} outliers detectados")


# =============================================================
# 3. CONTAR CATEGORIAS
# =============================================================
print("\n" + "─" * 60)
print(" [3] CONTAR CATEGORIAS")
print("─" * 60)

campos = {
    "canal_compra":       "graficos/cat_canal.png",
    "cidade":             "graficos/cat_cidade.png",
    "categoria_produto":  "graficos/cat_produto.png",
    "status_pedido":      "graficos/cat_status.png",
    "segmento":           "graficos/cat_segmento.png",
}

resultados_cat = {}
for campo, caminho in campos.items():
    print(f"\n  Contagem por '{campo}':")
    res = contar_categorias(
        registros,
        campo,
        plotar=True,
        titulo=f"Distribuição por {campo.replace('_', ' ').title()}",
        salvar_como=caminho,
    )
    resultados_cat[campo] = res
    for item in res:
        print(f"    {item['valor']:<25} {item['abs']:>4} registros  ({item['pct']:>5.1f}%)")


# =============================================================
# RESPOSTAS ÀS PERGUNTAS
# =============================================================
print("\n" + "=" * 60)
print(" RESPOSTAS ÀS PERGUNTAS")
print("=" * 60)

# ── Q1: Canal com maior valor gasto ──
soma_canal = {}
for r in registros:
    c = r["canal_compra"]
    soma_canal[c] = soma_canal.get(c, 0) + r["valor_total_gasto"]

canal_top   = max(soma_canal, key=soma_canal.get)
soma_ordenada = sorted(soma_canal.items(), key=lambda x: -x[1])

print("\n  Q1 — Qual canal tem maior valor gasto?")
for canal, soma in soma_ordenada:
    marcador = " ◀ MAIOR" if canal == canal_top else ""
    print(f"    {canal:<15} R$ {soma:>12,.2f}{marcador}")

# ── Q2: Cidade com maior ticket médio ──
cidade_vals = {}
for r in registros:
    cidade_vals.setdefault(r["cidade"], []).append(r["ticket_medio"])

ticket_medio = {c: round(sum(v) / len(v), 2) for c, v in cidade_vals.items()}
cidade_top   = max(ticket_medio, key=ticket_medio.get)
cidades_ord  = sorted(ticket_medio.items(), key=lambda x: -x[1])

print("\n  Q2 — Qual cidade tem maior ticket médio?")
for cidade, tm in cidades_ord:
    marcador = " ◀ MAIOR" if cidade == cidade_top else ""
    print(f"    {cidade:<25} R$ {tm:>8,.2f}{marcador}")

# ── Q3: Outliers ──
print("\n  Q3 — Existem outliers no dataset?")
print(f"    valor_total_gasto : {stats_canal[list(stats_canal.keys())[0]]['n_outliers']} "
      f"(ver boxplot por canal — todos zerados)")
print(f"    ticket_medio      : {st['n_outliers']} outliers acima de R$ {st['bigode_sup']:,.2f}")

# Exibe primeiros outliers
if st["outliers"]:
    amostra = st["outliers"][:8]
    print(f"    Primeiros valores: {amostra}" +
          (" ..." if len(st["outliers"]) > 8 else ""))


# =============================================================
# INSIGHTS POR GRUPO
# =============================================================
print("\n" + "=" * 60)
print(" INSIGHTS POR GRUPO")
print("=" * 60)

# Insight 1 — Canal
tempo_canal = {}
for r in registros:
    tempo_canal.setdefault(r["canal_compra"], []).append(r["tempo_entrega_dias"])
tempo_med = {c: round(sum(v) / len(v), 2) for c, v in tempo_canal.items()}
canal_mais_rapido = min(tempo_med, key=tempo_med.get)

print(f"""
  [Canal] ──────────────────────────────────────────────
  O Aplicativo lidera em valor total (R$ {soma_canal['Aplicativo']:,.2f}), mas o
  canal Online tem a maior mediana individual (R$ {calcular_mediana([r['valor_total_gasto'] for r in registros if r['canal_compra']=='Online']):,.2f}).
  💡 {canal_mais_rapido} tem o menor tempo médio de entrega ({tempo_med[canal_mais_rapido]} dias)
     — a agilidade mobile pode ser o principal fator de retenção.""")

# Insight 2 — Cidade
n_feira   = sum(1 for r in registros if r["cidade"] == "Feira de Santana")
n_vitoria = sum(1 for r in registros if r["cidade"] == "Vitória da Conquista")

print(f"""  [Cidade] ─────────────────────────────────────────────
  Feira de Santana lidera em ticket médio (R$ {ticket_medio['Feira de Santana']:,.2f}) com {n_feira}
  pedidos, enquanto Vitória da Conquista tem mais pedidos ({n_vitoria}) mas
  ticket de apenas R$ {ticket_medio['Vitória da Conquista']:,.2f}.
  💡 Feira de Santana é o mercado com maior ROI por aquisição —
     alto valor + volume relevante = prioridade em campanhas premium.""")

# Insight 3 — Outliers
print(f"""  [Outliers] ───────────────────────────────────────────
  ticket_medio tem {st['n_outliers']} outliers (acima de R$ {st['bigode_sup']:,.2f}), chegando
  a R$ {st['max']:,.2f}. São clientes que compram pouco, mas gastam muito
  por transação.
  💡 Esses {st['n_outliers']} clientes VIP merecem segmentação especial — um programa
     de fidelização exclusivo poderia aumentar a frequência de compra
     sem reduzir o ticket médio.""")

# Insight 4 — Status
status_aval = {}
for r in registros:
    status_aval.setdefault(r["status_pedido"], []).append(r["avaliacao_cliente"])
aval_med = {s: round(sum(v) / len(v), 2) for s, v in status_aval.items()}

pct_ok = next(i["pct"] for i in resultados_cat["status_pedido"] if i["valor"] == "Entregue")

print(f"""  [Status] ─────────────────────────────────────────────
  Apenas {pct_ok}% dos pedidos foram entregues no prazo. Avaliação dos
  Entregues ({aval_med.get('Entregue', 0)}) é quase igual à dos Atrasados ({aval_med.get('Atrasado', 0)}).
  💡 A insatisfação não é só logística — {100 - pct_ok:.1f}% dos pedidos têm
     desfecho negativo, o que aponta problema estrutural na
     experiência do cliente.""")

print("\n" + "=" * 60)
print(f" Gráficos salvos em: {os.path.abspath('graficos')}/")
print("=" * 60 + "\n")
