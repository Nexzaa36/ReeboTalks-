
from pathlib import Path
from collections import Counter
from datetime import datetime
from openpyxl import load_workbook


PROJECT_ROOT = Path(__file__).resolve().parents[2]

FILE_PATH = (
    PROJECT_ROOT
    / "datasets"
    / "raw"
    / "phonepay_raw_data.xlsx"
)

SHEET_NAME = "RAW_DATA_UPI"


def profile_dataset():

    print("\n========== REEBOTALKS DATA PROFILING ==========\n")

    if not FILE_PATH.exists():
        print("Dataset file not found!")
        return

    workbook = load_workbook(
        FILE_PATH,
        read_only=True,
        data_only=True
    )

    sheet = workbook[SHEET_NAME]

    rows = sheet.iter_rows(values_only=True)

    headers = next(rows)
    column_index = {
        name: index for index, name in enumerate(headers)
    }

    missing_values = Counter()
    status_counts = Counter()
    app_counts = Counter()
    category_counts = Counter()
    state_counts = Counter()
    city_counts = Counter()

    transaction_ids = set()
    duplicate_ids = 0

    total_records = 0
    total_amount = 0
    invalid_amounts = 0

    min_date = None
    max_date = None

    for row in rows:

        total_records += 1

        # Missing values
        for index, value in enumerate(row):
            if value is None or (
                isinstance(value, str) and not value.strip()
            ):
                missing_values[headers[index]] += 1

        # Duplicate transaction IDs
        transaction_id = row[column_index["Transaction_ID"]]

        if transaction_id is not None:
            if transaction_id in transaction_ids:
                duplicate_ids += 1
            else:
                transaction_ids.add(transaction_id)

        # Transaction amount
        amount = row[column_index["Amount_INR"]]

        if isinstance(amount, (int, float)):
            total_amount += amount
        else:
            invalid_amounts += 1

        # Transaction date
        transaction_date = row[
            column_index["Transaction_Date"]
        ]

        if isinstance(transaction_date, datetime):
            if min_date is None or transaction_date < min_date:
                min_date = transaction_date

            if max_date is None or transaction_date > max_date:
                max_date = transaction_date

        # Category distributions
        status_counts[row[column_index["Status"]]] += 1
        app_counts[row[column_index["UPI_App"]]] += 1

        category_counts[
            row[column_index["Merchant_Category"]]
        ] += 1

        state_counts[row[column_index["State"]]] += 1
        city_counts[row[column_index["City"]]] += 1

    workbook.close()

    print(f"Total records: {total_records}")
    print(f"Total columns: {len(headers)}")

    print("\n--- Missing Values ---")

    for column in headers:
        print(f"{column}: {missing_values[column]}")

    print("\n--- Duplicate Transactions ---")
    print(f"Duplicate Transaction IDs: {duplicate_ids}")

    print("\n--- Transaction Amount ---")
    print(f"Total amount: ₹{total_amount:,.2f}")
    print(f"Invalid amounts: {invalid_amounts}")

    print("\n--- Transaction Date Range ---")
    print(f"First date: {min_date}")
    print(f"Last date: {max_date}")

    print("\n--- Transaction Status ---")
    print(status_counts.most_common())

    print("\n--- UPI Applications ---")
    print(app_counts.most_common())

    print("\n--- Merchant Categories (Top 10) ---")
    print(category_counts.most_common(10))

    print("\n--- Top 10 States ---")
    print(state_counts.most_common(10))

    print("\n--- Top 10 Cities ---")
    print(city_counts.most_common(10))

    print("\n========== PROFILING COMPLETED ==========\n")


if __name__ == "__main__":
    profile_dataset()
