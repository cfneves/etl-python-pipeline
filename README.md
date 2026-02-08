
Implementei um pipeline ETL completo em Python seguindo boas práticas de engenharia de dados.
O fluxo trabalha com camadas raw, processed e curated, valida dados com Pandera, usa Parquet como formato final e possui logging profissional.
O pipeline é modular, executável via script e já está preparado para orquestração futura.


O objetivo principal desse projeto é o aperfeiçoamento no conhecimento do processo de ETL do início até o fim, passando por todas as etapas. Assim como o conhecimento de novas ferramentas e bibliotecas que são utilizadas para desenvolver e facilitar o processo de desenvolvimento do processo de ETL. Extraímos os dados, transformá-los para gerar novos dados e resultados e carregar em novos repositórios de dados para que sejam utilizados por ferramentas, pessoas e algoritmos. Criamos novos modelos de dados para futuras representação e facilitação do entendimento dessas informações.

Liguagem: Python / Bibliotecas: Pandas e Pandera / Ferramenta: Jupyter

O QUE É O ETL:

ETL – Extract, Transform e Load (Extração, Transformação e Carregamento de dados). Extract: Os dados podem ser extraídos de diferentes fontes de dados, podendo ser base de dados (internas e externas), arquivos (csv, Jason), Excel, Texto, PDF, API (facebook, twitter), BI e etc. E podem ser processadas em lotes (através do processo Batch) ou Real Time (tempo real). Transform: Os dados são propagados para a área de preparação, onde são transformados e limpos. Load: Carregados no data warehouse.

POR QUE UTILIZAR PROCESSO ETL?

Quando a empresa precisa tomar uma decisão ela analisa os dados, mas por vezes esses dados estão disponíveis em diferentes fontes, podendo ser até mesmo em fontes externas. O processo ETL faz a junção, organização e limpeza de forma consistente, confiável e íntegra.

TERMOS TÉCNICOS:

DATA SOURCES: As diferentes fontes de dados que armazenam os dados que serão extraídos e carregados para data warehouse.
PIPELINE (Segmentação dos processos): Dentro desse contexto acontece: Validação, Limpeza, Transformação, Agregação, Normalização e Carregamento.
DATA FLOW: caminho dos dados, até serem carregados e disponibilizados para ferramentas de análises de dados.
BI RESULTS: Ferramentas de análise: OLAP Analysis, Data Mining, Data Visualization, Reports, Dashboards e Alerts
FERRAMENTAS / PACOTES PARA PYTHON:

Apache Airflow: Concebido pelos Engenheiros do Airbnb. Utilizada também pela Tesla e Spotify
Luigi: Construido pela Spotify. Ele permite a construção de ferramentas de visualização, recuperação de falhas de forma mais fácil e tranquila, ele também tem uma interface por linha de comando.
Bonobo: Kit de ferramentas de processamento para se trabalhar com etl em python de forma rápida e sua principal característica é ele permite executar processos em paralelo.
Bubbles: Conjunto de ferramentas para processar, auditar e excepcionar dados. O seu foco esta na compreensão e na transparência do processo de ETL.
Petl: Pacote ETL de uso geral, projetado para facilidade do uso e construção do processo ETL. Ele é fácil para se trabalhar, mas ele não consegue trabalhar com dados muito grandes.
Pandas: Muito parecido com o Petl , mas o Pandas tem um conjunto de dataframes e ele pode ser utilizado com uma quantidade maior de dados que o Petl.
FONTE DOS DADOS:

CENIPA - Centro de Investigação e Prevenção de Acidentes Aeronáuticos
https://www2.fab.mil.br/cenipa/
Clique em: Acesso a informação / Dados abertos / Base de dados de ocorrências aeronáuticas.
Nessa base de dados poderemos encontrar informações sobre as aeronaves envolvidas nessas ocorrências, as fatalidades, local, data, horário dos eventos e informações típicas de investigações de acidentes. Todas essas informações estão disponíveis em arquivos CSV e para entender como esses dados estão relacionados é importante conhecer o modelo de dados fornecido pelo próprio CENIPA, essa etapa também pode ser chamada de análise exploratória.


# Pipeline ETL com Python

## 📌 Sobre o Projeto
Este repositório contém um **pipeline completo de ETL (Extract, Transform, Load)** desenvolvido em Python, com foco em **boas práticas de Engenharia de Dados**.

O projeto demonstra como sair de dados brutos até dados prontos para consumo analítico, utilizando:
- validação de dados
- organização em camadas
- formatos eficientes
- código modular e executável

---

## 🎯 Objetivo
O objetivo deste projeto é demonstrar, de forma prática e profissional, como construir um **ETL organizado, confiável e reprodutível**, semelhante ao que é utilizado em ambientes reais de dados.

Ele pode ser utilizado como:
- projeto de portfólio
- base para estudos em engenharia de dados
- ponto de partida para pipelines produtivos

---

## 🗂️ Fonte dos Dados
Os dados utilizados são públicos e foram obtidos a partir do:

- **CENIPA — Centro de Investigação e Prevenção de Acidentes Aeronáuticos**
- Base de dados de ocorrências aeronáuticas
- Fonte oficial: https://www2.fab.mil.br/cenipa/

O conjunto de dados contém informações sobre ocorrências, como data, localidade, classificação e recomendações emitidas.

---

## 🏗️ Arquitetura do Projeto

O pipeline segue o padrão clássico de **camadas de dados**:


- **Raw**: dados brutos, sem tratamento  
- **Processed**: dados extraídos e validados  
- **Curated**: dados tratados, enriquecidos e prontos para consumo  

### Estrutura de pastas
data/
├── raw/
│ └── ocorrencia.csv
│
├── processed/
│ └── ocorrencia_extraida.parquet
│
└── curated/
├── ocorrencia_modelada.parquet
├── ocorrencia_publicada.parquet
└── dw_ocorrencias.sqlite

src/
├── extract.ipynb
├── transform.ipynb
├── load.ipynb
├── etl/
│ ├── extract.py
│ ├── transform.py
│ ├── load.py
│ ├── pipeline.py
│ └── config.py
└── main.py

logs/
└── etl.log


## 🔄 Funcionamento do Pipeline

### 1️⃣ Extract
- Leitura do arquivo CSV bruto
- Padronização de tipos de dados
- Validação de estrutura e regras com **Pandera**
- Armazenamento em formato **Parquet**

📂 Saída:

*************
data/processed/ocorrencia_extraida.parquet

### 2️⃣ Transform
- Limpeza e normalização dos dados
- Criação de colunas derivadas (ano, mês, dia)
- Criação de indicadores auxiliares
- Nova validação de qualidade

📂 Saída:

*************
data/curated/ocorrencia_modelada.parquet

---

### 3️⃣ Load
O carregamento final é configurável e pode:
- Publicar os dados em Parquet
- Exportar para CSV
- Carregar em banco SQLite

📂 Saída principal:

*************
data/curated/ocorrencia_publicada.parquet

---

## 🧪 Qualidade e Validação de Dados
A qualidade dos dados é garantida com o uso da biblioteca **Pandera**, que permite:
- validação de tipos
- regras de negócio
- falha controlada em caso de inconsistência

Caso ocorra erro, o pipeline é interrompido e os detalhes são registrados em log.

---

## 📝 Logging
Todo o pipeline possui **logging profissional**, com registros:
- no console
- em arquivo (`logs/etl.log`)

Cada etapa registra início, fim, quantidade de registros e eventuais erros.

---

## ▶️ Como Executar o Projeto

### 1️⃣ Criar ambiente virtual
```bash
python -m venv .venv

**************

Ativar:
# Windows
.venv\Scripts\activate

*********

Instalar dependências
pip install -r requirements.txt

********
Executar o pipeline completo
python src/main.py

**********

Configuração do Load
No arquivo src/main.py, é possível definir o modo de carga:
load_mode = "PUBLISH_PARQUET"

Opções disponíveis:

PUBLISH_PARQUET
EXPORT_CSV
LOAD_SQLITE
ALL

**********
Tecnologias Utilizadas

Python
Pandas
Pandera
Parquet (PyArrow)
SQLite
Logging
Jupyter Notebook
VS Code

*********
Resultado
- Ao final da execução, o pipeline:
- processa os dados de ponta a ponta
- garante qualidade e consistência
- entrega dados prontos para análise
- serve como base para evolução com orquestradores de dados