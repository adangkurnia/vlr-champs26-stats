import argparse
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

URL = "https://www.vlr.gg/event/stats/2766/valorant-champions-2026"


def main():
    # Create a command-line argument parser.
    parser = argparse.ArgumentParser()
    # Require the VLR page URL and output folder name from the command line.
    parser.add_argument("--url", default=URL, help="VLR event stats URL")
    parser.add_argument(
        "--name",
        default="shanghai_26",
        help="Name used for output files",
    )
    # Parse the supplied options into attributes on args.
    args = parser.parse_args()

    raw_path = f"data/{args.name}/raw/raw_data.parquet"
    clean_path = f"data/{args.name}/clean/clean_data.parquet"

    # Scrape data from url and load them to parquet
    raw_df = extract_table(url=args.url)
    load_to_parquet(
        raw_df,
        raw_path,
        compression="gzip",
        keep_index=False,
    )
    # Transform data from scraped data and load them to parquet
    silver_df = transform_to_dataframe(raw_path)
    clean_df = clean_scraped_data(silver_df)
    load_to_parquet(
        clean_df,
        clean_path,
        compression="gzip",
        keep_index=False,
    )


if __name__ == "__main__":
    try:
        main()
    except RuntimeError:
        logging.error("Failed to run pipleine.")  # noqa: LOG015
        sys.exit(1)
