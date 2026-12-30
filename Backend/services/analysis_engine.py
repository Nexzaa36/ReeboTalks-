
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

    print("\n========== TEST COMPLETED ==========\n")
