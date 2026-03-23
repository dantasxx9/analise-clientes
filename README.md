# Análise de Clientes — Loops & Funções Python

Projeto de análise de dados com funções reutilizáveis para calcular
mediana, gerar boxplots e contar categorias.

---

## Estrutura do projeto

```
analise_clientes/
│
├── dataset_clientes_funcoes_mineracao.csv   ← dataset principal
├── funcoes.py                               ← as 3 funções (importável)
├── main.py                                  ← script principal de análise
├── requirements.txt                         ← dependências
├── README.md                                ← este arquivo
│
└── graficos/                                ← criada ao rodar main.py
    ├── boxplot_canais.png
    ├── boxplot_ticket_medio.png
    ├── cat_canal.png
    ├── cat_cidade.png
    ├── cat_produto.png
    ├── cat_status.png
    └── cat_segmento.png
```

---

## Como rodar no VS Code

### 1. Abrir a pasta no VS Code
```
File → Open Folder → selecione a pasta analise_clientes
```

### 2. Criar e ativar um ambiente virtual (recomendado)
Abra o terminal do VS Code (`Ctrl + '`) e rode:

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependências
```bash
pip install -r requirements.txt
```

### 4. Executar a análise
```bash
python main.py
```

Ou pressione `F5` com o arquivo `main.py` aberto (certifique-se de
selecionar o interpretador do venv em `Ctrl+Shift+P` →
*Python: Select Interpreter*).

---

## Funções disponíveis em funcoes.py

### `calcular_mediana(valores)`
```python
from funcoes import calcular_mediana

med = calcular_mediana([100, 200, 300, 400, 500])
print(med)   # 300
```

### `gerar_boxplot(dados, titulo, xlabel, ylabel, salvar_como)`
```python
from funcoes import gerar_boxplot

stats = gerar_boxplot(
    dados={"Online": [100, 250, 400], "App": [150, 300, 4500]},
    titulo="Valor por Canal",
    salvar_como="graficos/meu_boxplot.png"
)
print(stats["App"]["n_outliers"])   # 1
```

### `contar_categorias(registros, campo, plotar, titulo, salvar_como)`
```python
from funcoes import contar_categorias

dados = [{"cidade": "SP"}, {"cidade": "RJ"}, {"cidade": "SP"}]
res = contar_categorias(dados, "cidade", plotar=False)
# [{'valor': 'SP', 'abs': 2, 'pct': 66.7}, ...]
```

---

## Perguntas respondidas pelo main.py

| Pergunta                            | Resposta                          |
|-------------------------------------|-----------------------------------|
| Canal com maior valor gasto?        | **Aplicativo** — R$ 359.807,02    |
| Cidade com maior ticket médio?      | **Feira de Santana** — R$ 599,39  |
| Existem outliers em valor_gasto?    | **Não** (IQR amplo, 0 outliers)   |
| Existem outliers em ticket_medio?   | **Sim** — 42 outliers (> R$1.052) |
