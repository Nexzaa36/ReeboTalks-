
from pathlib import Path
from openpyxl import load_workbook

# Locate the dataset
PROJECT_ROOT = Path(__file__).resolve().parents[2]

FILE_PATH = (
    PROJECT_ROOT
    / "datasets"
    / "raw"
    / "phonepay_raw_data.xlsx"
)


def inspect_dataset():

    print("\n========== REEBOTALKS DATASET INSPECTION ==========\n")

    if not FILE_PATH.exists():
        print("ERROR: Dataset file not found!")
        print(f"Expected location: {FILE_PATH}")
        return

    print(f"File: {FILE_PATH.name}")
    print(f"Size: {FILE_PATH.stat().st_size / (1024 * 1024):.2f} MB")

    print("\nOpening Excel workbook...")

    # Read-only mode avoids loading the entire workbook into memory
    workbook = load_workbook(
        FILE_PATH,
        read_only=True,
        data_only=True
    )

    print("\nAvailable sheets:")

    for sheet_name in workbook.sheetnames:
        print(f"\n--- Sheet: {sheet_name} ---")

        sheet = workbook[sheet_name]

        print(f"Rows: {sheet.max_row}")
        print(f"Columns: {sheet.max_column}")

        print("\nFirst 6 rows:")

        for row in sheet.iter_rows(
            min_row=1,
            max_row=6,
            values_only=True
        ):
            print(row)

    workbook.close()

    print("\n========== INSPECTION COMPLETED ==========\n")


if __name__ == "__main__":
    inspect_dataset()
