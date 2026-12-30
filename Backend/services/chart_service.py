
import json
import plotly.graph_objects as go
from plotly.utils import PlotlyJSONEncoder


class ChartService:

    def create_chart(self, chart_type, analysis_type, result):

        # No chart needed for simple numerical answers
        if chart_type == "none" or not isinstance(result, dict):
            return None

        if not result:
            return None

        labels = list(result.keys())
        values = list(result.values())

        title_map = {
            "transactions_by_app": "Transactions by UPI App",
            "transactions_by_state": "Transactions by State",
            "amount_by_state": "Transaction Amount by State",
            "transactions_by_category": "Transactions by Merchant Category",
            "status_distribution": "Transaction Status Distribution"
        }

        title = title_map.get(
            analysis_type,
            "UPI Transaction Analysis"
        )

        if chart_type == "bar":

            figure = go.Figure(
                data=[
                    go.Bar(
                        x=labels,
                        y=values,
                        text=values,
                        textposition="auto"
                    )
                ]
            )

            figure.update_layout(
                title=title,
                xaxis_title="Category",
                yaxis_title="Transaction Amount (INR)"
                if analysis_type == "amount_by_state"
                else "Number of Transactions",
                template="plotly_white"
            )

        elif chart_type == "pie":

            figure = go.Figure(
                data=[
                    go.Pie(
                        labels=labels,
                        values=values,
                        hole=0.35
                    )
                ]
            )

            figure.update_layout(
                title=title,
                template="plotly_white"
            )

        else:
            return None

        # Convert Plotly figure into JSON-compatible data
        return json.loads(
            json.dumps(
                figure.to_dict(),
                cls=PlotlyJSONEncoder
            )
        )


if __name__ == "__main__":

    from backend.data.loader import load_dataset
    from backend.services.analysis_engine import AnalysisEngine

    print("\n========== REEBOTALKS CHART SERVICE TEST ==========\n")

    df = load_dataset()
    engine = AnalysisEngine(df)

    service = ChartService()

    test_result = engine.get_transactions_by_app()

    chart = service.create_chart(
        chart_type="bar",
        analysis_type="transactions_by_app",
        result=test_result
    )

    if chart:
        print("Chart generated successfully!")
        print("Chart title:", chart["layout"]["title"]["text"])
        print("Chart type:", chart["data"][0]["type"])
        print("Number of categories:", len(chart["data"][0]["x"]))
    else:
        print("Chart generation failed!")

    print("\n========== TEST COMPLETED ==========\n")
