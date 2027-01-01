
import json

from groq import RateLimitError

from backend.data.loader import load_dataset
from backend.services.query_parser import QueryParser
from backend.services.analysis_engine import AnalysisEngine
from backend.services.chart_service import ChartService
from backend.services.groq_service import GroqService


class InsightService:

    def __init__(self):

        print("Initializing ReeboTalks Insight Service...")

        self.df = load_dataset()
        self.parser = QueryParser()
        self.engine = AnalysisEngine(self.df)
        self.chart_service = ChartService()
        self.groq = GroqService()

        print("ReeboTalks Insight Service initialized successfully!")

    # ---------------------------------------
    # PREPARE SMALL AI RESULTS
    # ---------------------------------------

    def prepare_ai_result(self, analysis_type, result):

        # Scatter plot: summarize the points instead of sending all 5,000.
        if analysis_type == "amount_vs_risk_scatter":

            amounts = result.get("x", [])
            risk_scores = result.get("y", [])

            if not amounts or not risk_scores:
                return {"total_points": 0}

            return {
                "total_points": min(len(amounts), len(risk_scores)),

                "transaction_amount": {
                    "minimum": round(min(amounts), 2),
                    "maximum": round(max(amounts), 2),
                    "average": round(sum(amounts) / len(amounts), 2)
                },

                "risk_score": {
                    "minimum": round(min(risk_scores), 2),
                    "maximum": round(max(risk_scores), 2),
                    "average": round(sum(risk_scores) / len(risk_scores), 2)
                }
            }

        # Box plot: summarize each UPI app's transaction amounts.
        if analysis_type == "amount_distribution_by_app":

            summary = {}

            for app, amounts in result.items():

                if not amounts:
                    continue

                sorted_amounts = sorted(amounts)

                middle = len(sorted_amounts) // 2

                summary[app] = {
                    "sample_count": len(amounts),

                    "minimum": round(min(amounts), 2),

                    "maximum": round(max(amounts), 2),

                    "average": round(
                        sum(amounts) / len(amounts), 2
                    ),

                    "median": round(
                        sorted_amounts[middle]
                        if len(sorted_amounts) % 2
                        else (
                            sorted_amounts[middle - 1]
                            + sorted_amounts[middle]
                        ) / 2,
                        2
                    )
                }

            return summary

        # Other analysis results remain unchanged.
        return result

    # ---------------------------------------
    # PROCESS USER QUERY
    # ---------------------------------------

    def process_query(self, user_query):

        try:

            # ---------------------------------------
            # UNDERSTAND USER QUERY USING GROQ
            # ---------------------------------------

            parsed_query = self.parser.parse_query(user_query)

            intent = parsed_query.get("intent")
            analysis_type = parsed_query.get("analysis_type")
            chart_type = parsed_query.get("chart_type", "none")
            filters = parsed_query.get("filters", {})
            response_mode = parsed_query.get("response_mode", "answer")

            # ---------------------------------------
            # GENERAL CHAT
            # ---------------------------------------

            if intent == "general_chat":

                return {
                    "success": True,
                    "intent": "general_chat",
                    "response_text": parsed_query.get("answer", ""),
                    "chart": None
                }

            # ---------------------------------------
            # FILTERED TRANSACTIONS
            # ---------------------------------------

            if intent == "filtered_transactions":

                status = filters.get("status")

                if not status:

                    return {
                        "success": False,
                        "intent": intent,
                        "response_text": "Please specify a transaction status.",
                        "chart": None
                    }

                result = self.engine.get_filtered_transactions(
                    status=status,
                    limit=50
                )

                if response_mode == "count":

                    count = result["total_count"]

                    return {
                        "success": True,
                        "intent": intent,
                        "analysis_type": "filtered_transactions",
                        "response_text": (
                            f"There are {count:,} {status.lower()} "
                            "transactions in your dataset."
                        ),
                        "result": count,
                        "chart": None
                    }

                return {
                    "success": True,
                    "intent": intent,
                    "analysis_type": "filtered_transactions",
                    "response_text": (
                        f"I found {result['total_count']:,} "
                        f"{status.lower()} transactions. "
                        f"Here are the first {result['displayed_count']} records."
                    ),
                    "result": result,
                    "chart": None
                }

            # ---------------------------------------
            # ANALYSIS FUNCTION MAPPING
            # ---------------------------------------

            analysis_functions = {

                # Existing analysis methods
                "total_transactions": "get_total_transactions",
                "total_amount": "get_total_amount",
                "success_rate": "get_success_rate",
                "average_amount": "get_average_amount",
                "transactions_by_app": "get_transactions_by_app",
                "transactions_by_state": "get_transactions_by_state",
                "amount_by_state": "get_amount_by_state",
                "transactions_by_category": "get_transactions_by_category",
                "status_distribution": "get_status_distribution",

                # New visualization methods
                "daily_transactions": "get_daily_transactions",
                "hourly_transactions": "get_hourly_transactions",
                "transaction_amount_distribution": "get_transaction_amount_distribution",
                "amount_vs_risk_scatter": "get_amount_vs_risk_scatter",
                "amount_distribution_by_app": "get_amount_distribution_by_app",
                "transactions_by_day_and_hour": "get_transactions_by_day_and_hour"
            }

            if analysis_type not in analysis_functions:

                return {
                    "success": False,
                    "intent": intent,
                    "response_text": (
                        "Sorry, I couldn't understand that analysis request."
                    ),
                    "chart": None
                }

            # ---------------------------------------
            # EXECUTE DATA ANALYSIS USING PYTHON
            # ---------------------------------------

            method_name = analysis_functions[analysis_type]

            analysis_function = getattr(
                self.engine,
                method_name,
                None
            )

            if analysis_function is None:

                return {
                    "success": False,
                    "intent": intent,
                    "analysis_type": analysis_type,
                    "response_text": (
                        f"The analysis method '{method_name}' "
                        "is not available yet."
                    ),
                    "chart": None
                }

            result = analysis_function()

            # ---------------------------------------
            # GENERATE CHART
            # Keep complete result for Plotly
            # ---------------------------------------

            chart = None

            if chart_type != "none":

                chart = self.chart_service.create_chart(
                    result=result,
                    analysis_type=analysis_type,
                    chart_type=chart_type
                )

            # ---------------------------------------
            # PREPARE COMPACT RESULT FOR GROQ
            # ---------------------------------------

            ai_result = self.prepare_ai_result(
                analysis_type=analysis_type,
                result=result
            )

            # ---------------------------------------
            # GENERATE AI INSIGHT USING GROQ
            # ---------------------------------------

            prompt = f"""
You are ReeboTalks, an AI-powered exploratory data analysis assistant.

Answer using ONLY the actual analysis result provided below.

Rules:
1. Use simple, clear English.
2. Directly answer the user's question.
3. Explain important patterns and insights.
4. Include exact numbers when relevant.
5. Format large numbers with commas.
6. Use ₹ for Indian currency.
7. Never invent statistics or conclusions.
8. Do not claim correlation or causation without evidence.
9. Keep the response concise and useful.
10. For chart-based questions, explain what the visualization represents.
11. If the result contains a sample, clearly identify it as a sample.

User question:
{user_query}

Analysis type:
{analysis_type}

Chart type:
{chart_type}

Actual dataset analysis summary:
{json.dumps(ai_result, default=str, ensure_ascii=False)}

Provide the explanation:
"""

            response_text = self.groq.generate_response(prompt)

            return {
                "success": True,
                "intent": intent,
                "analysis_type": analysis_type,
                "response_text": response_text,
                "result": result,
                "chart": chart
            }

        # ---------------------------------------
        # GROQ RATE LIMIT ERROR
        # ---------------------------------------

        except RateLimitError as error:

            print("Groq Rate Limit Error:", str(error))

            return {
                "success": False,
                "intent": "error",
                "response_text": (
                    "ReeboTalks has temporarily reached its Groq AI "
                    "request limit. Please wait for the quota to reset "
                    "and try again."
                ),
                "error": "groq_rate_limit",
                "chart": None
            }

        # ---------------------------------------
        # GENERAL ERROR HANDLING
        # ---------------------------------------

        except Exception as error:

            print("Insight Service Error:", str(error))

            return {
                "success": False,
                "intent": "error",
                "response_text": (
                    "Something went wrong while processing your request. "
                    "Please try again."
                ),
                "error": str(error),
                "chart": None
            }


# ===========================================
# TESTING
# ===========================================

if __name__ == "__main__":

    print("\n========== REEBOTALKS INSIGHT SERVICE TEST ==========\n")

    service = InsightService()

    test_queries = [
        "Hello!",
        "What do you do?",
        "What is the full form of UPI?",
        "Show me only successful transactions.",
        "How many transactions failed?",
        "Which UPI app has the highest number of transactions?",
        "Show transaction amount versus risk score as a scatter plot.",
        "Compare transaction amount distributions across UPI apps using a box plot."
    ]

    for query in test_queries:

        print("\n-------------------------------------------")
        print("User:", query)

        response = service.process_query(query)

        print("Intent:", response.get("intent"))
        print("Success:", response.get("success"))
        print("Response:", response.get("response_text"))

        result = response.get("result")

        if result is not None:

            if isinstance(result, dict) and (
                response.get("analysis_type") == "filtered_transactions"
            ):

                print("Total matching records:", result["total_count"])
                print("Displayed records:", result["displayed_count"])

            elif response.get("analysis_type") in [
                "amount_vs_risk_scatter",
                "amount_distribution_by_app"
            ]:

                print("Full chart data retained for visualization.")

            else:

                print("Result:", result)

        print("Chart generated:", response.get("chart") is not None)

        print("-------------------------------------------")

    print("\n========== TEST COMPLETED ==========\n")
