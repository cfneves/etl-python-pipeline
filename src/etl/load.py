from __future__ import annotations
from pathlib import Path
import logging
import sqlite3

import pandas as pd


def ensure_parent_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def publish_parquet(df: pd.DataFrame, out_path: Path, logger: logging.Logger) -> None:
    ensure_parent_dir(out_path)
    df.to_parquet(out_path, index=False)
    logger.info("LOAD | PUBLISH_PARQUET -> %s", out_path)


def export_csv(df: pd.DataFrame, out_path: Path, logger: logging.Logger) -> None:
    ensure_parent_dir(out_path)
    df.to_csv(out_path, index=False, encoding="utf-8")
    logger.info("LOAD | EXPORT_CSV -> %s", out_path)


def load_sqlite(df: pd.DataFrame, db_path: Path, table_name: str, logger: logging.Logger) -> None:
    ensure_parent_dir(db_path)
    with sqlite3.connect(db_path) as conn:
        df.to_sql(table_name, conn, if_exists="replace", index=False)
    logger.info("LOAD | LOAD_SQLITE -> %s | tabela: %s", db_path, table_name)


def run_load(
    in_parquet: Path,
    published_parquet: Path,
    curated_csv: Path,
    sqlite_db: Path,
    logger: logging.Logger,
    load_mode: str = "PUBLISH_PARQUET",
) -> None:
    logger.info("LOAD | Início | mode=%s", load_mode)
    logger.info("LOAD | Input: %s", in_parquet)

    if not in_parquet.exists():
        logger.error("LOAD | Arquivo não encontrado: %s", in_parquet)
        raise FileNotFoundError(f"Arquivo não encontrado: {in_parquet}")

    df = pd.read_parquet(in_parquet)
    logger.info("LOAD | Linhas: %d | Colunas: %d", len(df), len(df.columns))

    required_cols = [
        "codigo_ocorrencia",
        "codigo_ocorrencia2",
        "ocorrencia_dia",
        "ocorrencia_uf",
        "total_recomendacoes",
        "ano_ocorrencia",
        "mes_ocorrencia",
        "dia_ocorrencia",
        "flg_possui_recomendacao",
    ]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        logger.error("LOAD | Colunas obrigatórias ausentes: %s", missing)
        raise ValueError(f"❌ Colunas obrigatórias ausentes no curated: {missing}")
    if df.empty:
        logger.error("LOAD | Dataset vazio")
        raise ValueError("❌ Dataset curated está vazio. Nada para carregar.")

    mode = load_mode.upper().strip()

    if mode == "PUBLISH_PARQUET":
        publish_parquet(df, published_parquet, logger)
    elif mode == "EXPORT_CSV":
        export_csv(df, curated_csv, logger)
    elif mode == "LOAD_SQLITE":
        load_sqlite(df, sqlite_db, "ocorrencia_modelada", logger)
    elif mode == "ALL":
        publish_parquet(df, published_parquet, logger)
        export_csv(df, curated_csv, logger)
        load_sqlite(df, sqlite_db, "ocorrencia_modelada", logger)
    else:
        raise ValueError("❌ load_mode inválido. Use: PUBLISH_PARQUET, EXPORT_CSV, LOAD_SQLITE, ALL")

    logger.info("LOAD | Fim")
