from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Configuração da página
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="ETL CENIPA",
    page_icon="✈",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
PUBLISHED_PARQUET = BASE_DIR / "data" / "curated" / "ocorrencia_publicada.parquet"
MODELED_PARQUET   = BASE_DIR / "data" / "curated" / "ocorrencia_modelada.parquet"
LOG_FILE          = BASE_DIR / "logs" / "etl.log"


# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    [data-testid="stSidebar"] { background-color: #0f172a; }
    [data-testid="stSidebar"] * { color: #e2e8f0 !important; }
    [data-testid="stSidebar"] hr { border-color: #334155; }

    .metric-card {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 20px 24px;
        color: #f1f5f9;
    }
    .metric-card .label {
        font-size: 0.78rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 6px;
    }
    .metric-card .value {
        font-size: 2rem;
        font-weight: 700;
        color: #38bdf8;
        line-height: 1.1;
    }
    .metric-card .sub {
        font-size: 0.78rem;
        color: #64748b;
        margin-top: 4px;
    }

    .status-badge-ok  { background:#16a34a22; color:#4ade80; border:1px solid #16a34a;
                        padding:4px 10px; border-radius:20px; font-size:0.78rem; font-weight:600; }
    .status-badge-err { background:#dc262622; color:#f87171; border:1px solid #dc2626;
                        padding:4px 10px; border-radius:20px; font-size:0.78rem; font-weight:600; }

    .section-title { font-size: 1.1rem; font-weight: 600;
                     color: #94a3b8; margin: 18px 0 10px; letter-spacing:0.04em; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame | None:
    path = PUBLISHED_PARQUET if PUBLISHED_PARQUET.exists() else MODELED_PARQUET
    if path.exists():
        return pd.read_parquet(path)
    return None


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## ✈ ETL CENIPA")
    st.markdown("---")
    page = st.radio(
        "Navegação",
        ["Visão Geral", "Análise de Dados", "Executar Pipeline", "Logs do ETL"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown(
        "<small>Dados públicos do <b>CENIPA</b><br>"
        "Centro de Investigação e Prevenção<br>de Acidentes Aeronáuticos — FAB</small>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Helpers de card
# ---------------------------------------------------------------------------
def metric_card(label: str, value: str, sub: str = "") -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="label">{label}</div>
            <div class="value">{value}</div>
            {"<div class='sub'>" + sub + "</div>" if sub else ""}
        </div>
        """,
        unsafe_allow_html=True,
    )


# ===========================================================================
# PÁGINA — Visão Geral
# ===========================================================================
if page == "Visão Geral":
    st.title("Visão Geral do Pipeline")

    df = load_data()

    if df is None:
        st.warning(
            "Nenhum dado encontrado. Execute o pipeline na aba **Executar Pipeline** primeiro."
        )
    else:
        total  = len(df)
        anos   = int(df["ano_ocorrencia"].max() - df["ano_ocorrencia"].min() + 1)
        ufs    = df["ocorrencia_uf"].nunique()
        com_rec = int(df["flg_possui_recomendacao"].sum())

        c1, c2, c3, c4 = st.columns(4)
        with c1: metric_card("Ocorrências", f"{total:,}", f"Total no dataset")
        with c2: metric_card("Anos cobertos", str(anos), f"{int(df['ano_ocorrencia'].min())} – {int(df['ano_ocorrencia'].max())}")
        with c3: metric_card("Estados (UF)", str(ufs), "com registros")
        with c4: metric_card("Com recomendação", f"{com_rec:,}", f"{com_rec/total*100:.1f}% do total")

        st.markdown("---")

        col_a, col_b = st.columns(2)

        with col_a:
            st.markdown('<div class="section-title">Ocorrências por ano</div>', unsafe_allow_html=True)
            por_ano = df.groupby("ano_ocorrencia").size().reset_index(name="total")
            fig = px.bar(
                por_ano, x="ano_ocorrencia", y="total",
                color_discrete_sequence=["#38bdf8"],
                labels={"ano_ocorrencia": "Ano", "total": "Ocorrências"},
            )
            fig.update_layout(
                plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
                font_color="#e2e8f0", xaxis=dict(gridcolor="#1e293b"),
                yaxis=dict(gridcolor="#1e293b"), margin=dict(l=0, r=0, t=10, b=0),
            )
            st.plotly_chart(fig, use_container_width=True)

        with col_b:
            st.markdown('<div class="section-title">Classificação das ocorrências</div>', unsafe_allow_html=True)
            if "ocorrencia_classificacao" in df.columns:
                por_class = df["ocorrencia_classificacao"].value_counts().reset_index()
                por_class.columns = ["classificacao", "total"]
                fig2 = px.pie(
                    por_class, names="classificacao", values="total",
                    color_discrete_sequence=px.colors.sequential.Blues_r,
                    hole=0.45,
                )
                fig2.update_layout(
                    plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
                    font_color="#e2e8f0", margin=dict(l=0, r=0, t=10, b=0),
                    legend=dict(bgcolor="#0f172a"),
                )
                st.plotly_chart(fig2, use_container_width=True)

        st.markdown('<div class="section-title">Top 10 estados por número de ocorrências</div>', unsafe_allow_html=True)
        por_uf = df.groupby("ocorrencia_uf").size().nlargest(10).reset_index(name="total")
        fig3 = px.bar(
            por_uf.sort_values("total"), x="total", y="ocorrencia_uf",
            orientation="h", color_discrete_sequence=["#0ea5e9"],
            labels={"total": "Ocorrências", "ocorrencia_uf": "Estado"},
        )
        fig3.update_layout(
            plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
            font_color="#e2e8f0", xaxis=dict(gridcolor="#1e293b"),
            yaxis=dict(gridcolor="#1e293b"), margin=dict(l=0, r=0, t=10, b=0),
        )
        st.plotly_chart(fig3, use_container_width=True)


# ===========================================================================
# PÁGINA — Análise de Dados
# ===========================================================================
elif page == "Análise de Dados":
    st.title("Análise de Dados")

    df = load_data()

    if df is None:
        st.warning("Nenhum dado disponível. Execute o pipeline primeiro.")
    else:
        with st.expander("Filtros", expanded=True):
            col1, col2, col3 = st.columns(3)

            anos_disp = sorted(df["ano_ocorrencia"].dropna().unique().tolist())
            anos_sel  = col1.multiselect("Ano", anos_disp, default=anos_disp[-5:] if len(anos_disp) >= 5 else anos_disp)

            ufs_disp = sorted(df["ocorrencia_uf"].dropna().unique().tolist())
            ufs_sel  = col2.multiselect("Estado (UF)", ufs_disp, default=[])

            class_disp = sorted(df["ocorrencia_classificacao"].dropna().unique().tolist()) if "ocorrencia_classificacao" in df.columns else []
            class_sel  = col3.multiselect("Classificação", class_disp, default=[])

        mask = df["ano_ocorrencia"].isin(anos_sel) if anos_sel else pd.Series([True] * len(df))
        if ufs_sel:
            mask &= df["ocorrencia_uf"].isin(ufs_sel)
        if class_sel and "ocorrencia_classificacao" in df.columns:
            mask &= df["ocorrencia_classificacao"].isin(class_sel)

        df_f = df[mask].copy()
        st.markdown(f"**{len(df_f):,}** registros encontrados com os filtros selecionados.")
        st.markdown("---")

        col_a, col_b = st.columns(2)

        with col_a:
            st.markdown('<div class="section-title">Distribuição mensal</div>', unsafe_allow_html=True)
            por_mes = df_f.groupby("mes_ocorrencia").size().reset_index(name="total")
            meses = {1:"Jan",2:"Fev",3:"Mar",4:"Abr",5:"Mai",6:"Jun",
                     7:"Jul",8:"Ago",9:"Set",10:"Out",11:"Nov",12:"Dez"}
            por_mes["mes_nome"] = por_mes["mes_ocorrencia"].map(meses)
            fig = px.bar(
                por_mes, x="mes_nome", y="total",
                color_discrete_sequence=["#6366f1"],
                labels={"mes_nome": "Mês", "total": "Ocorrências"},
            )
            fig.update_layout(
                plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
                font_color="#e2e8f0", xaxis=dict(gridcolor="#1e293b"),
                yaxis=dict(gridcolor="#1e293b"), margin=dict(l=0, r=0, t=10, b=0),
            )
            st.plotly_chart(fig, use_container_width=True)

        with col_b:
            st.markdown('<div class="section-title">Recomendações por classificação</div>', unsafe_allow_html=True)
            if "ocorrencia_classificacao" in df_f.columns:
                rec = df_f.groupby("ocorrencia_classificacao")["total_recomendacoes"].sum().reset_index()
                fig2 = px.bar(
                    rec.sort_values("total_recomendacoes"),
                    x="total_recomendacoes", y="ocorrencia_classificacao",
                    orientation="h", color_discrete_sequence=["#a78bfa"],
                    labels={"total_recomendacoes": "Total de recomendações", "ocorrencia_classificacao": ""},
                )
                fig2.update_layout(
                    plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
                    font_color="#e2e8f0", xaxis=dict(gridcolor="#1e293b"),
                    yaxis=dict(gridcolor="#1e293b"), margin=dict(l=0, r=0, t=10, b=0),
                )
                st.plotly_chart(fig2, use_container_width=True)

        st.markdown('<div class="section-title">Dados brutos</div>', unsafe_allow_html=True)
        cols_show = [c for c in [
            "codigo_ocorrencia", "ocorrencia_dia", "ocorrencia_classificacao",
            "ocorrencia_cidade", "ocorrencia_uf", "total_recomendacoes",
            "flg_possui_recomendacao",
        ] if c in df_f.columns]
        st.dataframe(df_f[cols_show].reset_index(drop=True), use_container_width=True, height=300)


# ===========================================================================
# PÁGINA — Executar Pipeline
# ===========================================================================
elif page == "Executar Pipeline":
    st.title("Executar Pipeline")

    st.markdown(
        "O pipeline lê o CSV bruto do CENIPA, valida, transforma e grava os dados "
        "em Parquet nas camadas **processed** e **curated**."
    )
    st.markdown("---")

    col_cfg, col_run = st.columns([2, 1])

    with col_cfg:
        st.markdown('<div class="section-title">Configuração</div>', unsafe_allow_html=True)
        load_mode = st.selectbox(
            "Modo de carga",
            ["PUBLISH_PARQUET", "EXPORT_CSV", "LOAD_SQLITE", "ALL"],
            help="Define o destino dos dados após a transformação.",
        )
        raw_csv = BASE_DIR / "data" / "raw" / "ocorrencia.csv"
        if raw_csv.exists():
            st.markdown(
                '<span class="status-badge-ok">CSV fonte encontrado</span>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<span class="status-badge-err">CSV fonte não encontrado em data/raw/ocorrencia.csv</span>',
                unsafe_allow_html=True,
            )

    with col_run:
        st.markdown('<div class="section-title">Executar</div>', unsafe_allow_html=True)
        run_btn = st.button("Rodar ETL", type="primary", use_container_width=True)

    if run_btn:
        if not raw_csv.exists():
            st.error("Arquivo de entrada não encontrado. Coloque o `ocorrencia.csv` em `data/raw/`.")
        else:
            main_script = BASE_DIR / "src" / "main.py"
            with st.spinner("Executando pipeline..."):
                result = subprocess.run(
                    [sys.executable, str(main_script), f"--load-mode={load_mode}"],
                    capture_output=True,
                    text=True,
                    cwd=str(BASE_DIR),
                )
            if result.returncode == 0:
                st.success("Pipeline executado com sucesso.")
                st.cache_data.clear()
            else:
                st.error("Pipeline falhou. Veja os detalhes abaixo.")
            if result.stdout:
                st.code(result.stdout, language="text")
            if result.stderr:
                st.code(result.stderr, language="text")

    st.markdown("---")
    st.markdown('<div class="section-title">Arquivos gerados</div>', unsafe_allow_html=True)

    outputs = [
        ("Processed", BASE_DIR / "data" / "processed" / "ocorrencia_extraida.parquet"),
        ("Curated (modelado)", BASE_DIR / "data" / "curated" / "ocorrencia_modelada.parquet"),
        ("Curated (publicado)", BASE_DIR / "data" / "curated" / "ocorrencia_publicada.parquet"),
        ("SQLite", BASE_DIR / "data" / "curated" / "dw_ocorrencias.sqlite"),
        ("CSV exportado", BASE_DIR / "data" / "curated" / "ocorrencia_modelada.csv"),
    ]

    for label, path in outputs:
        exists = path.exists()
        badge  = f'<span class="status-badge-ok">{label}</span>' if exists else f'<span class="status-badge-err">{label}</span>'
        size   = f"  —  {path.stat().st_size / 1024:.1f} KB" if exists else "  —  não gerado"
        st.markdown(f"{badge} <small style='color:#64748b'>{size}</small>", unsafe_allow_html=True)
        st.markdown("<div style='margin-bottom:6px'></div>", unsafe_allow_html=True)


# ===========================================================================
# PÁGINA — Logs do ETL
# ===========================================================================
elif page == "Logs do ETL":
    st.title("Logs do ETL")

    if not LOG_FILE.exists():
        st.info("Nenhum log encontrado. Execute o pipeline para gerar o arquivo `logs/etl.log`.")
    else:
        col1, col2 = st.columns([3, 1])
        n_lines = col2.number_input("Últimas N linhas", min_value=20, max_value=500, value=100, step=20)

        lines = LOG_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
        tail  = lines[-int(n_lines):]

        col2.markdown(f"<small>{len(lines)} linhas no total</small>", unsafe_allow_html=True)

        if col2.button("Limpar logs", use_container_width=True):
            LOG_FILE.write_text("", encoding="utf-8")
            st.rerun()

        errors   = [l for l in tail if "ERROR" in l]
        warnings = [l for l in tail if "WARNING" in l]

        c1, c2 = st.columns(2)
        c1.metric("Erros nas últimas linhas",   len(errors))
        c2.metric("Avisos nas últimas linhas", len(warnings))

        st.markdown("---")
        st.code("\n".join(tail), language="text")
