# =============================================================
#  funcoes.py — Funções reutilizáveis de análise de dados
#  Projeto: Análise de Clientes
# =============================================================

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns


# ─────────────────────────────────────────────
# 1. CALCULAR MEDIANA
# ─────────────────────────────────────────────
def calcular_mediana(valores: list) -> float:
    """
    Calcula a mediana de uma lista de valores numéricos.

    Parâmetros:
        valores (list): lista de números inteiros ou floats.

    Retorna:
        float: valor mediano da lista.

    Exemplo:
        >>> calcular_mediana([1, 3, 5, 7, 9])
        5
        >>> calcular_mediana([2, 4, 6, 8])
        5.0
    """
    if not valores:
        raise ValueError("A lista não pode estar vazia.")

    s = sorted(valores)   # ordena sem modificar a lista original
    n = len(s)
    meio = n // 2

    # s[~meio] == s[n - 1 - meio]: espelho do índice central
    return round((s[meio] + s[~meio]) / 2, 2)


# ─────────────────────────────────────────────
# 2. GERAR BOXPLOT
# ─────────────────────────────────────────────
def gerar_boxplot(dados: dict, titulo: str = "Boxplot",
                  xlabel: str = "Grupos", ylabel: str = "Valores",
                  salvar_como: str = None) -> dict:
    """
    Plota um boxplot comparativo para múltiplos grupos e retorna
    as estatísticas calculadas (Q1, mediana, Q3, IQR, outliers).

    Parâmetros:
        dados       (dict): chaves = rótulos, valores = lista de números.
                            Ex: {"Online": [100, 200], "App": [150, 300]}
        titulo      (str) : título do gráfico.
        xlabel      (str) : rótulo do eixo X.
        ylabel      (str) : rótulo do eixo Y.
        salvar_como (str) : caminho para salvar a imagem (opcional).
                            Ex: "graficos/boxplot_canais.png"

    Retorna:
        dict: estatísticas por grupo com Q1, mediana, Q3, IQR,
              bigode_inf, bigode_sup, n_outliers e lista de outliers.

    Exemplo:
        >>> stats = gerar_boxplot(
        ...     {"A": [10, 20, 30], "B": [15, 25, 200]},
        ...     titulo="Comparativo"
        ... )
        >>> stats["B"]["n_outliers"]
        1
    """
    if not dados:
        raise ValueError("O dicionário 'dados' não pode estar vazio.")

    # ── calcula estatísticas com loop manual ──
    estatisticas = {}
    for grupo, valores in dados.items():
        s = sorted(valores)
        n = len(s)

        def _med(lst):
            m = len(lst) // 2
            return (lst[m] + lst[~m]) / 2

        q1  = _med(s[: n // 2])
        med = calcular_mediana(s)
        q3  = _med(s[n // 2 + n % 2 :])
        iqr = q3 - q1
        lim_inf = q1 - 1.5 * iqr
        lim_sup = q3 + 1.5 * iqr

        outliers = [round(v, 2) for v in s if v < lim_inf or v > lim_sup]

        estatisticas[grupo] = {
            "min":        round(min(s), 2),
            "Q1":         round(q1, 2),
            "mediana":    round(med, 2),
            "Q3":         round(q3, 2),
            "max":        round(max(s), 2),
            "IQR":        round(iqr, 2),
            "bigode_inf": round(max(min(s), lim_inf), 2),
            "bigode_sup": round(min(max(s), lim_sup), 2),
            "n_outliers": len(outliers),
            "outliers":   outliers,
        }

    # ── cores por grupo ──
    cores = ["#4B6EE8", "#9B8DE8", "#3AAFA9", "#E06B3F",
             "#E9A23B", "#5AAF79", "#E06B6B"]
    grupos  = list(dados.keys())
    listas  = list(dados.values())
    palette = [cores[i % len(cores)] for i in range(len(grupos))]

    # ── plotagem ──
    fig, ax = plt.subplots(figsize=(max(7, len(grupos) * 2), 6))
    fig.patch.set_facecolor("#FAFAFA")
    ax.set_facecolor("#FAFAFA")

    bp = ax.boxplot(
        listas,
        labels=grupos,
        patch_artist=True,
        medianprops=dict(color="white", linewidth=2.5),
        whiskerprops=dict(linewidth=1.5, linestyle="--"),
        capprops=dict(linewidth=1.5),
        flierprops=dict(marker="o", markersize=5, alpha=0.6),
        boxprops=dict(linewidth=1.5),
    )

    for patch, cor in zip(bp["boxes"], palette):
        patch.set_facecolor(cor)
        patch.set_alpha(0.75)
    for flier, cor in zip(bp["fliers"], palette):
        flier.set_markerfacecolor(cor)
        flier.set_markeredgecolor(cor)
    for whisker, cor in zip(
        [w for pair in zip(bp["whiskers"][::2], bp["whiskers"][1::2])
         for w in pair],
        [c for c in palette for _ in range(2)],
    ):
        whisker.set_color(cor)
    for cap, cor in zip(
        [c for pair in zip(bp["caps"][::2], bp["caps"][1::2]) for c in pair],
        [c for c in palette for _ in range(2)],
    ):
        cap.set_color(cor)

    ax.set_title(titulo, fontsize=14, fontweight="bold", pad=14)
    ax.set_xlabel(xlabel, fontsize=11, labelpad=8)
    ax.set_ylabel(ylabel, fontsize=11, labelpad=8)
    ax.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda x, _: f"R${x:,.0f}".replace(",", "."))
    )
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    sns.despine(ax=ax, left=False)

    # anotação de outliers
    for i, (grupo, vals) in enumerate(estatisticas.items(), start=1):
        if vals["n_outliers"]:
            ax.annotate(
                f'{vals["n_outliers"]} outlier(s)',
                xy=(i, vals["bigode_sup"]),
                xytext=(i + 0.35, vals["bigode_sup"]),
                fontsize=8, color=palette[i - 1],
                arrowprops=dict(arrowstyle="->", color=palette[i - 1],
                                lw=0.8),
            )

    plt.tight_layout()

    if salvar_como:
        import os
        os.makedirs(os.path.dirname(salvar_como) or ".", exist_ok=True)
        plt.savefig(salvar_como, dpi=150, bbox_inches="tight")
        print(f"  [✓] Boxplot salvo em: {salvar_como}")

    plt.show()
    plt.close()

    return estatisticas


# ─────────────────────────────────────────────
# 3. CONTAR CATEGORIAS
# ─────────────────────────────────────────────
def contar_categorias(registros: list, campo: str,
                      plotar: bool = True,
                      titulo: str = None,
                      salvar_como: str = None) -> list:
    """
    Conta a frequência absoluta e relativa de cada valor em 'campo',
    opcionalmente plota um gráfico de barras horizontais.

    Parâmetros:
        registros   (list): lista de dicionários (registros do dataset).
        campo       (str) : nome da chave/coluna a contar.
        plotar      (bool): se True, exibe o gráfico (padrão: True).
        titulo      (str) : título do gráfico (auto-gerado se None).
        salvar_como (str) : caminho para salvar a imagem (opcional).

    Retorna:
        list[dict]: lista ordenada por frequência decrescente, cada item
                    contendo 'valor', 'abs' (contagem) e 'pct' (%).

    Exemplo:
        >>> dados = [{"cor": "azul"}, {"cor": "verde"}, {"cor": "azul"}]
        >>> contar_categorias(dados, "cor", plotar=False)
        [{'valor': 'azul', 'abs': 2, 'pct': 66.7},
         {'valor': 'verde', 'abs': 1, 'pct': 33.3}]
    """
    if not registros:
        raise ValueError("A lista 'registros' não pode estar vazia.")

    # ── loop de contagem ──
    contagem = {}
    for r in registros:
        chave = r.get(campo, "N/A")
        contagem[chave] = contagem.get(chave, 0) + 1

    total = sum(contagem.values())

    resultado = sorted(
        [{"valor": k, "abs": v, "pct": round(v / total * 100, 1)}
         for k, v in contagem.items()],
        key=lambda x: -x["abs"],
    )

    if plotar:
        cores = ["#4B6EE8", "#9B8DE8", "#3AAFA9", "#E06B3F",
                 "#E9A23B", "#5AAF79", "#E06B6B", "#B0C8FF"]
        rotulos = [r["valor"] for r in resultado]
        valores  = [r["abs"]   for r in resultado]
        pcts     = [r["pct"]   for r in resultado]
        palette  = [cores[i % len(cores)] for i in range(len(rotulos))]

        fig, ax = plt.subplots(figsize=(9, max(3, len(rotulos) * 0.65 + 1.5)))
        fig.patch.set_facecolor("#FAFAFA")
        ax.set_facecolor("#FAFAFA")

        bars = ax.barh(rotulos[::-1], valores[::-1],
                       color=palette[::-1], height=0.6, alpha=0.85)

        for bar, pct, val in zip(bars, pcts[::-1], valores[::-1]):
            ax.text(
                bar.get_width() + max(valores) * 0.01,
                bar.get_y() + bar.get_height() / 2,
                f"{val}  ({pct}%)",
                va="center", ha="left", fontsize=10,
            )

        ax.set_title(titulo or f"Contagem por {campo}",
                     fontsize=13, fontweight="bold", pad=12)
        ax.set_xlabel("Frequência absoluta", fontsize=10)
        ax.set_xlim(0, max(valores) * 1.25)
        ax.grid(axis="x", linestyle="--", alpha=0.35)
        sns.despine(ax=ax)
        plt.tight_layout()

        if salvar_como:
            import os
            os.makedirs(os.path.dirname(salvar_como) or ".", exist_ok=True)
            plt.savefig(salvar_como, dpi=150, bbox_inches="tight")
            print(f"  [✓] Gráfico salvo em: {salvar_como}")

        plt.show()
        plt.close()

    return resultado
