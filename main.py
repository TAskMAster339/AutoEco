#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "pandas",
#     "requests",
#     "python-dotenv",
#     "openpyxl",
# ]
# ///
# filepath: c:\projects\AutoEco\main.py
import argparse
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

from logger import setup_logger
from parser import parse_single_receipt, save_dataframe

# Load environment variables from .env file
load_dotenv()

PROVERKA_URL: str = os.getenv(
    "PROVERKA_URL",
    "https://proverkacheka.com/api/v1/check/get",
)
TOKEN: str = os.getenv("API_TOKEN", "your_token_here")

# Initialize logger
logger = setup_logger("autoeco", log_file=Path("logs/autoeco.log"))


def download_receipt(qraw: str, data_path: Path) -> dict:
    """
    Download receipt from API and save to JSON file.

    Args:
        qraw: QR raw data from receipt
        data_path: Path to directory for saving JSON files

    Returns:
        JSON response as dictionary
    """
    logger.info("Starting POST request to %s", PROVERKA_URL)

    response = requests.post(
        PROVERKA_URL,
        json={"qrraw": qraw, "token": TOKEN},
    )

    response.raise_for_status()
    logger.info("Request successful, status code: %d", response.status_code)

    result_json: dict = response.json()

    data_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(tz=UTC).strftime("%Y%m%d_%H%M%S")
    filename = data_path / f"response_{timestamp}.json"

    with filename.open("w", encoding="utf-8") as f:
        json.dump(result_json, f, ensure_ascii=False, indent=2)

    logger.info("Response saved to %s", filename)
    return result_json


def add_receipt_to_database(
    receipt_data: dict,
    csv_path: Path,
    excel_path: Path,
    format_type: str = "detailed",
) -> pd.DataFrame:
    """
    Parse single receipt and append to existing database (CSV/Excel).

    Simply appends new receipt data to the end of the database without any checks.
    User guarantees that receipt is unique.

    Args:
        receipt_data: Receipt data as dict (from API response)
        csv_path: Path to CSV database file
        excel_path: Path to Excel database file
        format_type: Output format type ("detailed" or "simple")

    Returns:
        Updated DataFrame with all receipts
    """
    logger.info("Adding receipt to database (format: %s)", format_type)

    # Parse the receipt data directly
    new_df = parse_single_receipt(receipt_data, "current_receipt", format_type)

    # Load existing database if it exists
    existing_df = pd.DataFrame()
    if csv_path.exists():
        try:
            existing_df = pd.read_csv(csv_path, encoding="utf-8-sig")
            logger.info("Loaded existing database with %d rows", len(existing_df))
        except Exception as e:
            logger.warning("Could not load existing CSV: %s", e)

    # Simply append new data to existing
    if not new_df.empty:
        combined_df = pd.concat([existing_df, new_df], ignore_index=True)
        logger.info("Added %d new items to database", len(new_df))
    else:
        combined_df = existing_df
        logger.warning("No new items to add (receipt may be empty)")

    # Save to both formats
    if not combined_df.empty:
        save_dataframe(combined_df, csv_path, file_format="csv")
        save_dataframe(combined_df, excel_path, file_format="excel")
        logger.info("Database updated: %d total items", len(combined_df))
    else:
        logger.warning("Database is empty, nothing to save")

    return combined_df


def main(qraw: str, format_type: str = "detailed") -> pd.DataFrame:
    """
    Full cycle: download receipt, parse to DataFrame, and save to database.

    This function adds ONE receipt to the existing database incrementally.

    Args:
        qraw: QR raw data from receipt
        format_type: Output format type ("detailed" or "simple")

    Returns:
        Updated DataFrame with all receipts including the new one
    """
    logger.info("=" * 60)
    logger.info("Starting full cycle for receipt processing")
    logger.info("=" * 60)  # Paths

    data_path = Path("data")
    output_path = Path("output")
    csv_path = output_path / "receipts.csv"
    excel_path = (
        output_path / "receipts.xlsx"
    )  # Step 1: Download receipt (saves JSON to disk for backup)
    logger.info("Step 1: Downloading receipt from API")
    receipt_data = download_receipt(qraw, data_path)

    # Step 2: Parse and add to database (using dict, not reading JSON file)
    logger.info("Step 2: Parsing receipt and updating database")
    updated_df = add_receipt_to_database(
        receipt_data,
        csv_path,
        excel_path,
        format_type,
    )

    logger.info("=" * 60)
    logger.info("Full cycle completed successfully")
    logger.info("Total receipts in database: %d items", len(updated_df))
    logger.info("=" * 60)

    return updated_df


def parse_arguments():
    """
    Parse command line arguments.

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description="AutoEco - Automatic receipt processing tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process single receipt QR code:
  python main.py "t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1"

  # Process multiple receipts:
  python main.py "qrcode1" "qrcode2" "qrcode3"

  # Process receipts from file (one QR code per line):
  python main.py -p receipts.txt        """,
    )

    parser.add_argument(
        "qrcodes",
        nargs="*",
        help="QR code strings from receipts (space-separated)",
    )
    parser.add_argument(
        "-p",
        "--path",
        type=str,
        help="Path to file containing QR codes (one per line)",
    )
    parser.add_argument(
        "-f",
        "--format",
        type=str,
        choices=["detailed", "simple"],
        default="detailed",
        help="Output format: 'detailed' (all columns) or 'simple' (income/expense)",
    )

    return parser.parse_args()


def cli_main():
    """
    CLI entry point for the application.
    This function is called when using 'uv run autoeco' or 'autoeco' command.
    """
    args = parse_arguments()

    qraw_list = []

    # Get QR codes from file first (has priority)
    if args.path:
        file_path = Path(args.path)
        if not file_path.exists():
            logger.error("File not found: %s", file_path)
            sys.exit(1)

        try:
            with file_path.open("r", encoding="utf-8") as f:
                qraw_list = [line.strip() for line in f if line.strip()]
            logger.info("Loaded %d receipt(s) from file: %s", len(qraw_list), file_path)
        except Exception as e:
            logger.error("Error reading file %s: %s", file_path, e)
            sys.exit(1)
    # Get QR codes from command line arguments
    elif args.qrcodes:
        qraw_list = args.qrcodes
        logger.info("Processing %d receipt(s) from command line", len(qraw_list))
    else:
        logger.error("Please provide QR codes or use -p flag with file path")
        logger.info("Run 'python main.py --help' for usage information")
        sys.exit(1)  # Process each receipt
    if not qraw_list:
        logger.warning("No QR codes to process")
        sys.exit(0)

    # Get format type from args
    format_type = args.format
    logger.info("Using output format: %s", format_type)

    for idx, qraw in enumerate(qraw_list, start=1):
        logger.info("Processing receipt %d/%d", idx, len(qraw_list))
        try:
            main(qraw, format_type)
        except Exception as e:
            logger.error("Error processing receipt %d: %s", idx, e)
            continue

    logger.info("All receipts processed successfully")


if __name__ == "__main__":
    cli_main()
