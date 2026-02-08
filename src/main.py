from etl.config import Paths
from etl.logger import setup_logging
from etl.pipeline import PipelineConfig, run_pipeline


def main() -> None:
    paths = Paths.build()
    logger = setup_logging(paths.log_file)

    # ajuste aqui se quiser:
    cfg = PipelineConfig(load_mode="PUBLISH_PARQUET")  # ou "ALL"

    run_pipeline(paths, cfg, logger)


if __name__ == "__main__":
    main()
