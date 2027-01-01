import pandas as pd
import numpy as np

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

    def get_average_amount(self):
        return self.get_average_transaction_amount()

    def get_daily_transactions(self):
        """Daily transaction counts for line and area charts."""

        dates = pd.to_datetime(
            self.df["Transaction_Date"],
            errors="coerce"
        )

        result = (
            self.df.assign(Date=dates.dt.strftime("%Y-%m-%d"))
            .dropna(subset=["Date"])
            .groupby("Date")
            .size()
            .sort_index()
        )

        return result.to_dict()

    def get_hourly_transactions(self):
        """Hourly transaction counts."""

        result = (
            self.df.groupby("Hour")
            .size()
            .sort_index()
        )

        return {
            str(int(hour)): int(count)
            for hour, count in result.items()
        }

    def get_transaction_amount_distribution(self, bins=20):
        """Grouped amount distribution for histogram visualization."""

        amounts = pd.to_numeric(
            self.df["Amount_INR"],
            errors="coerce"
        ).dropna()

        if amounts.empty:
            return {"labels": [], "counts": []}

        counts, edges = np.histogram(
            amounts,
            bins=bins
        )

        labels = [
            f"₹{edges[i]:,.0f} - ₹{edges[i + 1]:,.0f}"
            for i in range(len(counts))
        ]

        return {
            "labels": labels,
            "counts": counts.astype(int).tolist()
        }

    def get_amount_vs_risk_scatter(self, sample_size=5000):
        """Transaction amount versus risk score."""

        columns = ["Amount_INR", "Risk_Score"]

        data = self.df[columns].copy()

        data["Amount_INR"] = pd.to_numeric(
            data["Amount_INR"],
            errors="coerce"
        )

        data["Risk_Score"] = pd.to_numeric(
            data["Risk_Score"],
            errors="coerce"
        )

        data = data.dropna()

        if len(data) > sample_size:
            data = data.sample(
                n=sample_size,
                random_state=42
            )

        return {
            "x": data["Amount_INR"].tolist(),
            "y": data["Risk_Score"].tolist()
        }

    def get_amount_distribution_by_app(self, sample_size=1500):
        """Transaction amounts grouped by UPI app for box plots."""

        result = {}

        for app, group in self.df.groupby("UPI_App"):

            amounts = pd.to_numeric(
                group["Amount_INR"],
                errors="coerce"
            ).dropna()

            if len(amounts) > sample_size:
                amounts = amounts.sample(
                    n=sample_size,
                    random_state=42
                )

            result[str(app)] = amounts.tolist()

        return result

    def get_transactions_by_day_and_hour(self):
        """Transaction volume by weekday and hour for heatmaps."""

        data = self.df.copy()

        dates = pd.to_datetime(
            data["Transaction_Date"],
            errors="coerce"
        )

        data["Weekday"] = dates.dt.day_name()

        weekday_order = [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday"
        ]

        data["Weekday"] = pd.Categorical(
            data["Weekday"],
            categories=weekday_order,
            ordered=True
        )

        data["Hour"] = pd.to_numeric(
            data["Hour"],
            errors="coerce"
        )

        result = (
            data.dropna(subset=["Weekday", "Hour"])
            .groupby(
                ["Weekday", "Hour"],
                observed=False
            )
            .size()
            .unstack(fill_value=0)
            .reindex(weekday_order, fill_value=0)
        )

        return {
            "x": [str(hour) for hour in result.columns],
            "y": result.index.tolist(),
            "z": result.values.tolist()
        }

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


    print("\nTesting new visualization analysis methods:")

    print("\nDaily transactions:")
    print(engine.get_daily_transactions())

    print("\nHourly transactions:")
    print(engine.get_hourly_transactions())

    print("\nAmount distribution:")
    print(engine.get_transaction_amount_distribution())

    print("\nAmount vs Risk Score:")
    scatter = engine.get_amount_vs_risk_scatter()
    print("Data points:", len(scatter["x"]))

    print("\nAmount distribution by UPI App:")
    print({
        app: len(values)
        for app, values in engine.get_amount_distribution_by_app().items()
    })

    print("\nTransactions by Day and Hour:")
    heatmap = engine.get_transactions_by_day_and_hour()
    print("Days:", heatmap["y"])
    print("Hours:", len(heatmap["x"]))


    print("\n========== TEST COMPLETED ==========\n")
