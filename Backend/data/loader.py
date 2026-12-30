
from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    PROJECT_ROOT
    / "datasets"
    / "processed"
    / "upi_transactions.csv"
)


def load_dataset():

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    df = pd.read_csv(
        DATASET_PATH,
        low_memory=False
    )

    # Convert transaction date into datetime format
    df["Transaction_Date"] = pd.to_datetime(
        df["Transaction_Date"],
        errors="coerce"
    )

    return df


if __name__ == "__main__":

    print("\n========== REEBOTALKS DATA LOADER ==========\n")

    data = load_dataset()

    print("Dataset loaded successfully!")
    print(f"Total records: {len(data)}")
    print(f"Total columns: {len(data.columns)}")

    print("\nColumn names:")
    print(data.columns.tolist())

    print("\nFirst 5 records:")
    print(data.head())

    print("\n========== LOADER TEST COMPLETED ==========\n")
