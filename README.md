# Pipeline ETL com Python — Ocorrências Aeronáuticas (CENIPA)

Um pipeline completo de ETL construído em Python para processar dados públicos do CENIPA (Centro de Investigação e Prevenção de Acidentes Aeronáuticos da FAB). Os dados cobrem ocorrências aeronáuticas registradas no Brasil e estão disponíveis em CSV no site oficial.

O projeto segue boas práticas de engenharia de dados: validação por camada com Pandera, armazenamento em Parquet, logging em arquivo e código modular por responsabilidade. Inclui um dashboard interativo em Streamlit para exploração dos dados após o processamento.

---

## O que este projeto faz

1. **Extrai** o CSV bruto, valida o schema com Pandera e salva em Parquet (camada `processed`)
2. **Transforma** os dados: normaliza texto, deriva colunas de data (ano/mês/dia) e cria indicadores auxiliares, com nova validação antes de salvar (camada `curated`)
3. **Carrega** o resultado em Parquet, CSV ou SQLite, conforme configuração
4. **Exibe** um dashboard Streamlit com filtros, gráficos e execução do pipeline pela interface

---

## Fonte dos dados

- **CENIPA — Centro de Investigação e Prevenção de Acidentes Aeronáuticos**
- Base de dados de ocorrências aeronáuticas (acesso aberto)
- Disponível em: https://www2.fab.mil.br/cenipa/ → Acesso à informação → Dados abertos

O CSV contém informações sobre aeronaves envolvidas, fatalidades, localidade, data, horário e recomendações emitidas nas investigações.

---

## Estrutura do projeto

```
etl-python-pipeline-main/
│
├── app.py                        # Dashboard Streamlit
├── requirements.txt
│
├── src/
│   ├── main.py                   # Ponto de entrada do pipeline
│   ├── extract.ipynb
│   ├── transform.ipynb
│   ├── load.ipynb
│   └── etl/
│       ├── config.py             # Caminhos e configurações
│       ├── extract.py            # Leitura, tipagem e validação
│       ├── transform.py          # Limpeza, derivações e validação
│       ├── load.py               # Parquet, CSV e SQLite
│       ├── pipeline.py           # Orquestra as três etapas
│       └── logger.py
│
├── data/
│   ├── raw/
│   │   └── ocorrencia.csv        # CSV de entrada (não versionado)
│   ├── processed/
│   │   └── ocorrencia_extraida.parquet
│   └── curated/
│       ├── ocorrencia_modelada.parquet
│       ├── ocorrencia_publicada.parquet
│       ├── ocorrencia_modelada.csv
│       └── dw_ocorrencias.sqlite
│
└── logs/
    └── etl.log
```

---

## Como executar

### 1. Criar e ativar o ambiente virtual

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate
```

### 2. Instalar dependências

```bash
pip install -r requirements.txt
```

### 3. Adicionar o CSV de entrada

Baixe o arquivo do CENIPA e coloque em:

```
data/raw/ocorrencia.csv
```

### 4. Executar o pipeline

```bash
python src/main.py
```

O modo de carga padrão é `PUBLISH_PARQUET`. Para alterar, edite `src/main.py`:

```python
load_mode = "ALL"  # PUBLISH_PARQUET | EXPORT_CSV | LOAD_SQLITE | ALL
```

### 5. Abrir o dashboard

```bash
streamlit run app.py
```

---

## Dashboard Streamlit

O app tem quatro seções:

| Seção | O que mostra |
|---|---|
| Visão Geral | Cards com totais, gráficos de ocorrências por ano, classificação e UF |
| Análise de Dados | Filtros por ano, estado e classificação; distribuição mensal; tabela de dados |
| Executar Pipeline | Escolha o modo de carga e rode o ETL diretamente pela interface |
| Logs do ETL | Últimas N linhas do `etl.log`, contagem de erros e opção de limpar |

---

## Camadas de dados

O pipeline segue o padrão Medallion (Raw → Processed → Curated):

| Camada | Descrição |
|---|---|
| **Raw** | CSV original, sem alterações |
| **Processed** | Tipos corrigidos, schema validado com Pandera, salvo em Parquet |
| **Curated** | Dados limpos, colunas derivadas (ano/mês/dia/flag), pronto para análise |

---

## Validação de dados

A validação acontece em duas etapas distintas com [Pandera](https://pandera.readthedocs.io/):

- **Extract**: verifica tipos, formato de hora (regex), tamanho de UF e ausência de nulos obrigatórios
- **Transform**: verifica as colunas derivadas (mês entre 1 e 12, dia entre 1 e 31, flag booleana)

Se qualquer regra falhar, o pipeline para e registra os detalhes no log.

---

## Tecnologias

- Python 3.11+
- [Pandas](https://pandas.pydata.org/) — manipulação de dados
- [Pandera](https://pandera.readthedocs.io/) — validação de schema
- [PyArrow](https://arrow.apache.org/docs/python/) — leitura e escrita Parquet
- [Streamlit](https://streamlit.io/) — dashboard interativo
- [Plotly](https://plotly.com/python/) — gráficos
- SQLite — banco relacional leve para carga opcional
- Jupyter — notebooks de exploração por etapa

---

## Objetivo do projeto

Projeto de portfólio para estudo e prática de engenharia de dados: construção de um ETL do zero, com atenção a qualidade de dados, modularidade e reprodutibilidade. Os padrões usados (camadas, validação por schema, logging, Parquet) são os mesmos encontrados em ambientes de dados em produção.
