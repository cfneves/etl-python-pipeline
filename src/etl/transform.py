from __future__ import annotations
from pathlib import Path
import logging

import pandas as pd
import pandera as pa
from pandera import Check


def ensure_parent_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def transform(in_parquet: Path, out_parquet: Path, logger: logging.Logger) -> Path:
    logger.info("TRANSFORM | Início")
    logger.info("TRANSFORM | Input: %s", in_parquet)

    if not in_parquet.exists():
        logger.error("TRANSFORM | Arquivo não encontrado: %s", in_parquet)
        raise FileNotFoundError(f"Arquivo não encontrado: {in_parquet}")

    df = pd.read_parquet(in_parquet)
    logger.info("TRANSFORM | Linhas: %d | Colunas: %d", len(df), len(df.columns))

    # Normalização
    text_cols = ["ocorrencia_classificacao", "ocorrencia_cidade", "ocorrencia_uf", "ocorrencia_aerodromo"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

    if "ocorrencia_uf" in df.columns:
        df["ocorrencia_uf"] = df["ocorrencia_uf"].str.upper()

    # Derivações
    df["ano_ocorrencia"] = df["ocorrencia_dia"].dt.year
    df["mes_ocorrencia"] = df["ocorrencia_dia"].dt.month
    df["dia_ocorrencia"] = df["ocorrencia_dia"].dt.day
    df["flg_possui_recomendacao"] = df["total_recomendacoes"] > 0

    # Dtypes estáveis
    df["ano_ocorrencia"] = df["ano_ocorrencia"].astype("Int64")
    df["mes_ocorrencia"] = df["mes_ocorrencia"].astype("Int64")
    df["dia_ocorrencia"] = df["dia_ocorrencia"].astype("Int64")
    df["flg_possui_recomendacao"] = df["flg_possui_recomendacao"].astype("boolean")

    schema_transform = pa.DataFrameSchema(
        {
            "ano_ocorrencia": pa.Column("Int64", nullable=False),
            "mes_ocorrencia": pa.Column("Int64", checks=Check.between(1, 12), nullable=False),
            "dia_ocorrencia": pa.Column("Int64", checks=Check.between(1, 31), nullable=False),
            "flg_possui_recomendacao": pa.Column("boolean", nullable=False),
        },
        strict=False,
        coerce=True,
    )

    try:
        df_validado = schema_transform.validate(df, lazy=True)
        logger.info("TRANSFORM | Validação OK")
    except pa.errors.SchemaErrors as e:
        logger.error("TRANSFORM | Validação falhou. Erros: %d", len(e.failure_cases))
        raise

    ensure_parent_dir(out_parquet)
    df_validado.to_parquet(out_parquet, index=False)
    logger.info("TRANSFORM | Output: %s", out_parquet)
    logger.info("TRANSFORM | Fim")
    return out_parquet
