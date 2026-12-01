import logging
import sys
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

from src.extract import extract_table
from src.load import load_to_parquet
from src.transform import clean_scraped_data, transform_to_dataframe

LOG_FILE = Path("logs/scraper_history.txt")

logger = logging.getLogger()
logger.setLevel(logging.INFO)

handler = TimedRotatingFileHandler(
    LOG_FILE, when="midnight", backupCount=3, encoding="utf-8"
)
handler.setLevel(logging.INFO)
handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
logger.addHandler(handler)

URL = "https://www.vlr.gg/event/stats/3134/game-changers-2026-championship-s-o-paulo"


def main():
    raw_df = extract_table(url=URL)
    load_to_parquet(
        raw_df,
        r"data\game_changers\raw\raw_data.parquet",
        compression="gzip",
        keep_index=False,
    )
    silver_df = transform_to_dataframe(r"data\game_changers\raw\raw_data.parquet")
    clean_df = clean_scraped_data(silver_df)
    load_to_parquet(
        clean_df,
        r"data\game_changers\clean\clean_data.parquet",
        compression="gzip",
        keep_index=False,
    )


if __name__ == "__main__":
    try:
        main()
    except RuntimeError:
        logging.error("Failed to run pipleine.")  # noqa: LOG015
        sys.exit(1)
