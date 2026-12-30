
from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_FILE = (
    PROJECT_ROOT
    / "datasets"
    / "raw"
    / "phonepay_raw_data.xlsx"
)

PROCESSED_DIR = PROJECT_ROOT / "datasets" / "processed"

OUTPUT_FILE = PROCESSED_DIR / "upi_transactions.csv"


def prepare_dataset():

    print("\n========== REEBOTALKS DATA PREPARATION ==========\n")

    if not RAW_FILE.exists():
        print("ERROR: Original dataset not found!")
        return

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    print("Reading RAW_DATA_UPI sheet...")

    df = pd.read_excel(
        RAW_FILE,
        sheet_name="RAW_DATA_UPI",
        engine="openpyxl"
    )

    print(f"Original records: {len(df)}")
    print(f"Original columns: {len(df.columns)}")

    print("\nSaving processed CSV...")

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8"
    )

    print("\n========== PREPARATION COMPLETED ==========")

    print(f"Processed file: {OUTPUT_FILE.name}")
    print(f"Records saved: {len(df)}")
    print(f"Columns saved: {len(df.columns)}")
    print(
        f"CSV file size: "
        f"{OUTPUT_FILE.stat().st_size / (1024 * 1024):.2f} MB"
    )

    print("\n============================================\n")


if __name__ == "__main__":
    prepare_dataset()
