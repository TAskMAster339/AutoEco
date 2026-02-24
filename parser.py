"""Parse receipts from JSON files and convert to pandas DataFrame."""

import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from constants import get_store_name, get_vat_rate
from logger import setup_logger

logger = setup_logger("parser", log_file=Path("logs/autoeco.log"))


def fix_space(s: str) -> str:
    return " ".join(s.strip().split())


def parse_single_receipt(
    receipt_data: dict,
    receipt_name: str = "receipt",
    format_type: str = "detailed",
) -> pd.DataFrame:
    """
    Parse a single receipt dict and convert to DataFrame.

    Each row represents one item from the receipt.

    Args:
        receipt_data: Receipt data as dict (already loaded from JSON or API)
        receipt_name: Name for logging purposes
        format_type: Output format type:
            - "detailed": Full format with all columns (default)
            - "simple": Simplified format with income/expense columns

    Returns:
        DataFrame with parsed receipt data
    """
    all_items = []  # Define columns based on format type
    if format_type == "simple":
        columns = ["Дата и время", "Магазин", "Товар", "Доход", "Расход"]
    else:  # detailed
        columns = [
            "Дата и время",
            "Магазин",
            "Товар",
            "Цена",
            "Количество",
            "Итоговая сумма",
            "НДС",
        ]

    try:
        # Extract main receipt info
        if "data" not in receipt_data or "json" not in receipt_data["data"]:
            logger.warning("Skipping %s - invalid structure", receipt_name)
            return pd.DataFrame(columns=columns)

        receipt_json = receipt_data["data"]["json"]

        # Extract common fields
        date_time_str = receipt_json.get("dateTime")
        shop_name_official = receipt_json.get("user", "").strip()

        # Convert official store name to human-readable name
        shop_name = get_store_name(shop_name_official)

        # Convert datetime format: 2026-02-15T19:02:00 -> 15.02.2026 19:02
        date_time_formatted = None
        if date_time_str:
            try:
                dt = datetime.fromisoformat(date_time_str)
                date_time_formatted = dt.strftime("%d.%m.%Y %H:%M")
            except ValueError:
                date_time_formatted = date_time_str

        # Extract items
        items = receipt_json.get("items", [])

        for item in items:
            # Convert price and sum from kopecks to rubles
            price_kopecks = item.get("price", 0)
            sum_kopecks = item.get("sum", 0)
            total_sum = sum_kopecks / 100.0 if sum_kopecks else 0.0

            if format_type == "simple":
                # Simple format: income/expense columns
                item_data = {
                    "Дата и время": date_time_formatted,
                    "Магазин": shop_name,
                    "Товар": fix_space(item.get("name")),
                    "Доход": 0.0,
                    "Расход": total_sum,
                }
            else:
                # Detailed format: all fields
                vat_code = item.get("nds")
                vat_rate = get_vat_rate(vat_code) if vat_code is not None else None

                item_data = {
                    "Дата и время": date_time_formatted,
                    "Магазин": shop_name,
                    "Товар": fix_space(item.get("name")),
                    "Цена": price_kopecks / 100.0 if price_kopecks else 0.0,
                    "Количество": item.get("quantity"),
                    "Итоговая сумма": total_sum,
                    "НДС": vat_rate,
                }

            all_items.append(item_data)

        logger.info("Processed %s - found %d items", receipt_name, len(items))

    except Exception as e:
        logger.error("Error processing receipt %s: %s", receipt_name, e)

    return pd.DataFrame(all_items)


def parse_single_receipt_from_file(
    json_file: Path,
    format_type: str = "detailed",
) -> pd.DataFrame:
    """
    Parse a single JSON receipt file and convert to DataFrame.

    This is a wrapper that reads JSON from file and calls parse_single_receipt.

    Args:
        json_file: Path to JSON receipt file
        format_type: Output format type ("detailed" or "simple")

    Returns:
        DataFrame with parsed receipt data
    """
    # Define columns based on format type
    if format_type == "simple":
        columns = ["Дата и время", "Магазин", "Товар", "Доход", "Расход"]
    else:
        columns = [
            "Дата и время",
            "Магазин",
            "Товар",
            "Цена",
            "Количество",
            "Итоговая сумма",
            "НДС",
        ]

    try:
        with json_file.open("r", encoding="utf-8") as f:
            receipt_data = json.load(f)
        return parse_single_receipt(receipt_data, json_file.name, format_type)
    except json.JSONDecodeError as e:
        logger.error("Error parsing JSON file %s: %s", json_file.name, e)
        return pd.DataFrame(columns=columns)
    except Exception as e:
        logger.error("Error reading file %s: %s", json_file.name, e)
        return pd.DataFrame(columns=columns)


def parse_receipts_to_dataframe(
    data_path: Path,
    format_type: str = "detailed",
) -> pd.DataFrame:
    """
    Parse all JSON receipt files in directory and convert to DataFrame.

    Each row represents one item from a receipt.

    Args:
        data_path: Path to directory containing JSON receipt files
        format_type: Output format type:
            - "detailed": Full format with all columns (default)
            - "simple": Simplified format with income/expense columns

    Returns:
        DataFrame with parsed receipt data
    """
    # Define columns based on format type
    if format_type == "simple":
        columns = ["Дата и время", "Магазин", "Товар", "Доход", "Расход"]
    else:
        columns = [
            "Дата и время",
            "Магазин",
            "Товар",
            "Цена",
            "Количество",
            "Итоговая сумма",
            "НДС",
        ]

    # Find all JSON files in directory
    json_files = list(data_path.glob("*.json"))

    if not json_files:
        logger.warning("No JSON files found in %s", data_path)
        return pd.DataFrame(columns=columns)

    logger.info("Found %d JSON files to process", len(json_files))

    # Parse each file and collect all dataframes
    all_dfs = []
    for json_file in json_files:
        df = parse_single_receipt_from_file(json_file, format_type)
        if not df.empty:
            all_dfs.append(df)

    # Combine all dataframes
    if all_dfs:
        combined_df = pd.concat(all_dfs, ignore_index=True)
        logger.info(
            "Created DataFrame with %d rows from %d files",
            len(combined_df),
            len(all_dfs),
        )
        return combined_df

    logger.warning("No data found in any files")
    return pd.DataFrame(columns=columns)


def save_dataframe(
    df: pd.DataFrame,
    output_path: Path,
    file_format: str = "csv",
) -> None:
    """
    Save DataFrame to file.

    Args:
        df: DataFrame to save
        output_path: Path for output file
        file_format: Output format ('csv' or 'excel')
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if file_format == "csv":
        df.to_csv(output_path, index=False, encoding="utf-8-sig")
        logger.info("DataFrame saved to CSV: %s", output_path)
    elif file_format == "excel":
        df.to_excel(output_path, index=False, engine="openpyxl")
        logger.info("DataFrame saved to Excel: %s", output_path)
    else:
        raise ValueError(f"Unsupported format: {file_format}")


if __name__ == "__main__":
    # Example usage
    data_directory = Path("data")
    df = parse_receipts_to_dataframe(data_directory)

    # Display info
    print("\n=== DataFrame Info ===")
    print(df.info())
    print("\n=== First 10 rows ===")
    print(df.head(10))

    # Save to CSV
    output_csv = Path("output/receipts.csv")
    save_dataframe(df, output_csv, file_format="csv")

    # Save to excel
    output_csv = Path("output/receipts.xlsx")
    save_dataframe(df, output_csv, file_format="excel")
