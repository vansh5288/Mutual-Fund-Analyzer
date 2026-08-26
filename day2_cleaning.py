from __future__ import annotations

import logging
from pathlib import Path

from data_ingestion import ingest_and_clean

ROOT = Path(__file__).resolve().parent
logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")
LOGGER = logging.getLogger(__name__)


def main() -> None:
    """Run the cleaning pipeline and report the outputs created."""
    outputs = ingest_and_clean()
    LOGGER.info("Cleaning completed successfully. Outputs: %s", outputs)


if __name__ == "__main__":
    main()