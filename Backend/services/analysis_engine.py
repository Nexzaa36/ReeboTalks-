
import pandas as pd


class AnalysisEngine:

    def __init__(self, dataframe: pd.DataFrame):
        self.df = dataframe.copy()

    def get_total_transactions(self):
        return int(len(self.df))

    def get_total_amount(self):
        return round(float(self.df["Amount_INR"].sum()), 2)

    def get_transactions_by_app(self):
        result = (
            self.df.groupby("UPI_App")
            .size()
            .sort_values(ascending=False)
        )
        return result.to_dict()

    def get_transactions_by_state(self):
        result = (
            self.df.groupby("State")
            .size()
            .sort_values(ascending=False)
        )
        return result.to_dict()

    def get_amount_by_state(self):
        result = (
            self.df.groupby("State")["Amount_INR"]
            .sum()
            .sort_values(ascending=False)
            .round(2)
        )
        return result.to_dict()

    def get_transactions_by_category(self):
        result = (
            self.df.groupby("Merchant_Category")
            .size()
            .sort_values(ascending=False)
        )
        return result.to_dict()

    def get_status_distribution(self):
        result = self.df["Status"].value_counts()
        return result.to_dict()

    def get_success_rate(self):
        total = len(self.df)

        if total == 0:
            return 0.0

        successful = (self.df["Status"] == "Success").sum()
        return round((successful / total) * 100, 2)

    def get_average_transaction_amount(self):
        if self.df.empty:
            return 0.0

        return round(float(self.df["Amount_INR"].mean()), 2)

    def get_filtered_transactions(self, status, limit=50):

        if status not in {"Success", "Failed", "Pending", "Refunded"}:
            raise ValueError("Invalid transaction status")

        filtered_df = self.df[
            self.df["Status"] == status
        ]

        total_count = len(filtered_df)

        display_columns = [
            "Transaction_ID",
            "Transaction_Date",
            "UPI_App",
            "State",
            "Merchant_Category",
            "Amount_INR",
            "Status"
        ]

        records_df = filtered_df[display_columns].head(limit).copy()

        records_df["Transaction_Date"] = (
            records_df["Transaction_Date"]
            .dt.strftime("%Y-%m-%d")
        )

        records_df = records_df.fillna("")

        return {
            "status": status,
            "total_count": int(total_count),
            "displayed_count": len(records_df),
            "records": records_df.to_dict(orient="records")
        }


if __name__ == "__main__":
    from backend.data.loader import load_dataset

    print("\n========== REEBOTALKS ANALYSIS ENGINE TEST ==========\n")

    df = load_dataset()
    engine = AnalysisEngine(df)

    print("Total Transactions:", engine.get_total_transactions())
    print("Total Transaction Amount:", engine.get_total_amount())
    print("Success Rate:", engine.get_success_rate(), "%")
    print("Average Transaction Amount:", engine.get_average_transaction_amount())

    print("\nTransactions by UPI App:")
    print(engine.get_transactions_by_app())

    print("\nTransactions by State:")
    print(engine.get_transactions_by_state())

    print("\nTransaction Amount by State:")
    print(engine.get_amount_by_state())

    print("\nStatus Distribution:")
    print(engine.get_status_distribution())

    print("\nTesting successful transaction filtering:")

    filtered = engine.get_filtered_transactions("Success")

    print("Status:", filtered["status"])
    print("Total matching records:", filtered["total_count"])
    print("Records displayed:", filtered["displayed_count"])

    print("\nFirst 5 successful transactions:")

    for record in filtered["records"][:5]:
        print(record)


    print("\n========== TEST COMPLETED ==========\n")
