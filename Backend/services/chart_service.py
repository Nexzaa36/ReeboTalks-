
import json

import plotly.graph_objects as go
from plotly.utils import PlotlyJSONEncoder


class ChartService:

    COLORS = [
        "#7567E8",
        "#A394F4",
        "#C5B8FF",
        "#5546B8",
        "#8B7CF6",
        "#E4DFFF",
        "#6C5CE7",
    ]

    def create_chart(self, chart_type, analysis_type, result):

        if chart_type == "none" or not isinstance(result, dict) or not result:
            return None

        title_map = {
            "transactions_by_app": "Transactions by UPI App",
            "transactions_by_state": "Transactions by State",
            "amount_by_state": "Transaction Amount by State",
            "transactions_by_category": "Transactions by Merchant Category",
            "status_distribution": "Transaction Status Distribution",
            "daily_transactions": "Daily Transaction Trends",
            "hourly_transactions": "Hourly Transaction Activity",
            "transaction_amount_distribution": "Transaction Amount Distribution",
            "amount_vs_risk_scatter": "Transaction Amount vs Risk Score",
            "amount_distribution_by_app": "Transaction Amount Distribution by UPI App",
            "transactions_by_day_and_hour": "Transactions by Weekday and Hour",
        }

        title = title_map.get(analysis_type, "UPI Transaction Analysis")

        figure = None

        # 1. Vertical bar chart
        if chart_type == "bar":

            labels = list(result.keys())
            values = list(result.values())

            figure = go.Figure(
                data=[
                    go.Bar(
                        x=labels,
                        y=values,
                        marker_color=self.COLORS[0],
                        marker_line_width=0,
                        hovertemplate="%{x}<br>Value: %{y:,}<extra></extra>",
                    )
                ]
            )

            figure.update_layout(
                xaxis_title="Category",
                yaxis_title="Amount (INR)" if analysis_type == "amount_by_state"
                else "Number of Transactions",
            )

        # 2. Horizontal bar chart
        elif chart_type == "horizontal_bar":

            labels = list(result.keys())
            values = list(result.values())

            figure = go.Figure(
                data=[
                    go.Bar(
                        x=values,
                        y=labels,
                        orientation="h",
                        marker_color=self.COLORS[1],
                        hovertemplate="%{y}<br>Value: %{x:,}<extra></extra>",
                    )
                ]
            )

            figure.update_layout(
                xaxis_title="Amount (INR)" if analysis_type == "amount_by_state"
                else "Number of Transactions",
                yaxis_title="Category",
            )

        # 3. Line chart
        elif chart_type == "line":

            labels = list(result.keys())
            values = list(result.values())

            figure = go.Figure(
                data=[
                    go.Scatter(
                        x=labels,
                        y=values,
                        mode="lines+markers",
                        line=dict(color=self.COLORS[0], width=3),
                        marker=dict(size=7, color=self.COLORS[3]),
                        hovertemplate="%{x}<br>Transactions: %{y:,}<extra></extra>",
                    )
                ]
            )

            figure.update_layout(
                xaxis_title="Date / Hour",
                yaxis_title="Number of Transactions",
            )

        # 4. Area chart
        elif chart_type == "area":

            labels = list(result.keys())
            values = list(result.values())

            figure = go.Figure(
                data=[
                    go.Scatter(
                        x=labels,
                        y=values,
                        mode="lines",
                        fill="tozeroy",
                        fillcolor="rgba(117, 103, 232, 0.20)",
                        line=dict(color=self.COLORS[0], width=3),
                        hovertemplate="%{x}<br>Transactions: %{y:,}<extra></extra>",
                    )
                ]
            )

            figure.update_layout(
                xaxis_title="Date / Hour",
                yaxis_title="Number of Transactions",
            )

        # 5. Pie chart
        elif chart_type == "pie":

            labels = list(result.keys())
            values = list(result.values())

            figure = go.Figure(
                data=[
                    go.Pie(
                        labels=labels,
                        values=values,
                        hole=0,
                        marker=dict(colors=self.COLORS),
                        textinfo="label+percent",
                        hovertemplate="%{label}<br>%{value:,} (%{percent})<extra></extra>",
                    )
                ]
            )

        # 6. Donut chart
        elif chart_type == "donut":

            labels = list(result.keys())
            values = list(result.values())

            figure = go.Figure(
                data=[
                    go.Pie(
                        labels=labels,
                        values=values,
                        hole=0.55,
                        marker=dict(colors=self.COLORS),
                        textinfo="label+percent",
                        hovertemplate="%{label}<br>%{value:,} (%{percent})<extra></extra>",
                    )
                ]
            )

        # 7. Histogram using pre-calculated bins
        elif chart_type == "histogram":

            if "labels" not in result or "counts" not in result:
                return None

            figure = go.Figure(
                data=[
                    go.Bar(
                        x=result["labels"],
                        y=result["counts"],
                        marker_color=self.COLORS[0],
                        hovertemplate="Amount Range: %{x}<br>Transactions: %{y:,}<extra></extra>",
                    )
                ]
            )

            figure.update_layout(
                xaxis_title="Transaction Amount (INR)",
                yaxis_title="Number of Transactions",
            )

        # 8. Scatter chart
        elif chart_type == "scatter":

            if "x" not in result or "y" not in result:
                return None

            figure = go.Figure(
                data=[
                    go.Scatter(
                        x=result["x"],
                        y=result["y"],
                        mode="markers",
                        marker=dict(
                            color=self.COLORS[0],
                            size=6,
                            opacity=0.55,
                        ),
                        hovertemplate="Amount: ₹%{x:,.2f}<br>Risk Score: %{y}<extra></extra>",
                    )
                ]
            )

            figure.update_layout(
                xaxis_title="Transaction Amount (INR)",
                yaxis_title="Risk Score",
            )

        # 9. Box plot
        elif chart_type == "box":

            figure = go.Figure()

            for index, (app, amounts) in enumerate(result.items()):

                if not isinstance(amounts, (list, tuple)) or not amounts:
                    continue

                figure.add_trace(
                    go.Box(
                        y=amounts,
                        name=app,
                        marker_color=self.COLORS[index % len(self.COLORS)],
                        boxmean=True,
                    )
                )

            if not figure.data:
                return None

            figure.update_layout(
                xaxis_title="UPI App",
                yaxis_title="Transaction Amount (INR)",
                showlegend=False,
            )

        # 10. Heatmap
        elif chart_type == "heatmap":

            if not all(key in result for key in ["x", "y", "z"]):
                return None

            figure = go.Figure(
                data=[
                    go.Heatmap(
                        x=result["x"],
                        y=result["y"],
                        z=result["z"],
                        colorscale=[
                            [0, "#F6F3FF"],
                            [0.3, "#C5B8FF"],
                            [0.6, "#8B7CF6"],
                            [1, "#5546B8"],
                        ],
                        hovertemplate=(
                            "Hour: %{x}<br>"
                            "Day: %{y}<br>"
                            "Transactions: %{z:,}"
                            "<extra></extra>"
                        ),
                        colorbar=dict(title="Transactions"),
                    )
                ]
            )

            figure.update_layout(
                xaxis_title="Hour of Day",
                yaxis_title="Day of Week",
            )

        else:
            return None

        # Common professional styling
        figure.update_layout(
            title=dict(
                text=title,
                x=0.02,
                xanchor="left",
                font=dict(size=20, color="#25213D"),
            ),
            template="plotly_white",
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(
                family="Arial, sans-serif",
                size=12,
                color="#39354F",
            ),
            margin=dict(l=55, r=30, t=75, b=55),
            hoverlabel=dict(
                bgcolor="#25213D",
                font_color="#FFFFFF",
            ),
            xaxis=dict(
                showgrid=False,
                zeroline=False,
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor="#EEEAF8",
                zeroline=False,
            ),
            autosize=True,
        )

        return json.loads(
            json.dumps(figure.to_dict(), cls=PlotlyJSONEncoder)
        )


# Test ChartService independently
if __name__ == "__main__":

    print("\n========== REEBOTALKS CHART SERVICE TEST ==========\n")

    chart_service = ChartService()

    test_cases = [
        (
            "bar",
            "transactions_by_app",
            {"PhonePe": 500, "Google Pay": 300, "Paytm": 200},
        ),
        (
            "horizontal_bar",
            "transactions_by_app",
            {"PhonePe": 500, "Google Pay": 300, "Paytm": 200},
        ),
        (
            "line",
            "daily_transactions",
            {"01 May": 100, "02 May": 150, "03 May": 120},
        ),
        (
            "area",
            "daily_transactions",
            {"01 May": 100, "02 May": 150, "03 May": 120},
        ),
        (
            "pie",
            "status_distribution",
            {"Success": 800, "Failed": 150, "Pending": 50},
        ),
        (
            "donut",
            "status_distribution",
            {"Success": 800, "Failed": 150, "Pending": 50},
        ),
        (
            "histogram",
            "transaction_amount_distribution",
            {"labels": ["0-100", "100-500", "500-1000"], "counts": [300, 200, 100]},
        ),
        (
            "scatter",
            "amount_vs_risk_scatter",
            {"x": [100, 200, 300], "y": [10, 30, 50]},
        ),
        (
            "box",
            "amount_distribution_by_app",
            {"PhonePe": [100, 200, 300], "Paytm": [150, 250, 350]},
        ),
        (
            "heatmap",
            "transactions_by_day_and_hour",
            {
                "x": list(range(24)),
                "y": ["Monday", "Tuesday"],
                "z": [[10] * 24, [20] * 24],
            },
        ),
    ]

    for chart_type, analysis_type, result in test_cases:

        chart = chart_service.create_chart(
            chart_type=chart_type,
            analysis_type=analysis_type,
            result=result,
        )

        if chart:
            print(f"PASS: {chart_type} chart created successfully.")
            print(f"      Title: {chart['layout']['title']['text']}")
        else:
            print(f"FAIL: {chart_type} chart could not be created.")

    print("\n========== TEST COMPLETED ==========\n")
