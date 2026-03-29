from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path


def get_base_dir() -> Path:
    # raiz do projeto baseada em src/etl/config.py -> volta 2 níveis
    return Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Paths:
    base_dir: Path

    # inputs
    raw_csv: Path

    # outputs
    processed_parquet: Path
    curated_parquet: Path
    published_parquet: Path
    curated_csv: Path
    sqlite_db: Path

    # logs
    logs_dir: Path
    log_file: Path

    @staticmethod
    def build() -> "Paths":
        base = get_base_dir()
        logs_dir = base / "logs"
        log_file = logs_dir / "etl.log"

        return Paths(
            base_dir=base,
            raw_csv=base / "data" / "raw" / "ocorrencia.csv",
            processed_parquet=base / "data" / "processed" / "ocorrencia_extraida.parquet",
            curated_parquet=base / "data" / "curated" / "ocorrencia_modelada.parquet",
            published_parquet=base / "data" / "curated" / "ocorrencia_publicada.parquet",
            curated_csv=base / "data" / "curated" / "ocorrencia_modelada.csv",
            sqlite_db=base / "data" / "curated" / "dw_ocorrencias.sqlite",
            logs_dir=logs_dir,
            log_file=log_file,
        )
