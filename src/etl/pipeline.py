from __future__ import annotations
import logging
from dataclasses import dataclass

from .config import Paths
from .extract import extract
from .transform import transform
from .load import run_load


@dataclass(frozen=True)
class PipelineConfig:
    load_mode: str = "PUBLISH_PARQUET"  # PUBLISH_PARQUET, EXPORT_CSV, LOAD_SQLITE, ALL


def run_pipeline(paths: Paths, cfg: PipelineConfig, logger: logging.Logger) -> None:
    logger.info("=====================================")
    logger.info("🚀 Iniciando ETL (Pipeline modular)")
    logger.info("BASE_DIR: %s", paths.base_dir)
    logger.info("LOAD_MODE: %s", cfg.load_mode)
    logger.info("=====================================")

    processed_path = extract(paths.raw_csv, paths.processed_parquet, logger)
    curated_path = transform(processed_path, paths.curated_parquet, logger)

    run_load(
        in_parquet=curated_path,
        published_parquet=paths.published_parquet,
        curated_csv=paths.curated_csv,
        sqlite_db=paths.sqlite_db,
        logger=logger,
        load_mode=cfg.load_mode,
    )

    logger.info("=====================================")
    logger.info("✅ ETL finalizado com sucesso")
    logger.info("=====================================")
