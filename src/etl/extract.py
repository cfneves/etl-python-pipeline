from __future__ import annotations
from pathlib import Path
import logging

import pandas as pd
import pandera as pa
from pandera import Check


def ensure_parent_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def extract(raw_csv: Path, out_parquet: Path, logger: logging.Logger) -> Path:
    logger.info("EXTRACT | Início")
    logger.info("EXTRACT | Input: %s", raw_csv)

    if not raw_csv.exists():
        logger.error("EXTRACT | Arquivo não encontrado: %s", raw_csv)
        raise FileNotFoundError(f"Arquivo não encontrado: {raw_csv}")

    df = pd.read_csv(
        raw_csv,
        sep=";",
        parse_dates=["ocorrencia_dia"],
        dayfirst=True,
        encoding="utf-8",
    )
    logger.info("EXTRACT | Linhas lidas: %d | Colunas: %d", len(df), len(df.columns))

    # Tipos
    text_cols = [
        "ocorrencia_classificacao",
        "ocorrencia_cidade",
        "ocorrencia_uf",
        "ocorrencia_aerodromo",
        "ocorrencia_hora",
    ]
    int_cols = [
        "codigo_ocorrencia",
        "codigo_ocorrencia2",
        "total_recomendacoes",
    ]

    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype("string")

    for col in int_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")

    schema_extract = pa.DataFrameSchema(
        {
            "codigo_ocorrencia": pa.Column("Int64", nullable=False),
            "codigo_ocorrencia2": pa.Column("Int64", nullable=False),
            "ocorrencia_classificacao": pa.Column("string", nullable=False),
            "ocorrencia_cidade": pa.Column("string", nullable=False),
            "ocorrencia_uf": pa.Column("string", checks=Check.str_length(2, 2), nullable=False),
            "ocorrencia_aerodromo": pa.Column("string", nullable=True),
            "ocorrencia_dia": pa.Column("datetime64[ns]", nullable=False),
            "ocorrencia_hora": pa.Column(
                "string",
                checks=Check.str_matches(r"^([0-1]?[0-9]|2[0-3]):([0-5][0-9])(:[0-5][0-9])?$"),
                nullable=True,
            ),
            "total_recomendacoes": pa.Column("Int64", nullable=False),
        },
        strict=False,
        coerce=True,
    )

    try:
        df_validado = schema_extract.validate(df, lazy=True)
        logger.info("EXTRACT | Validação OK")
    except pa.errors.SchemaErrors as e:
        logger.error("EXTRACT | Validação falhou. Erros: %d", len(e.failure_cases))
        raise

    ensure_parent_dir(out_parquet)
    df_validado.to_parquet(out_parquet, index=False)
    logger.info("EXTRACT | Output: %s", out_parquet)
    logger.info("EXTRACT | Fim")
    return out_parquet
