
import json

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

    def process_query(self, user_query):

        try:

            parsed_query = self.parser.parse_query(user_query)

            intent = parsed_query.get("intent")
            analysis_type = parsed_query.get("analysis_type")
            chart_type = parsed_query.get("chart_type", "none")
            filters = parsed_query.get("filters", {})
            response_mode = parsed_query.get("response_mode", "summary")

            # ---------------------------------------
            # GENERAL CHAT
            # ---------------------------------------

            if intent == "general_chat":

                prompt = f"""
You are ReeboTalks, an AI-powered conversational
Exploratory Data Analysis assistant.

Help users understand UPI transactions, digital
payments, and their dataset.

Answer naturally using simple and friendly English.
Do not invent dataset statistics.

User question:
{user_query}

Answer:
"""

                answer = self.groq.generate_response(prompt)

                return {
                    "success": True,
                    "intent": "general_chat",
                    "response_text": answer,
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

                "total_transactions": "get_total_transactions",

                "total_amount": "get_total_amount",

                "success_rate": "get_success_rate",

                "average_amount": "get_average_amount",

                "transactions_by_app": "get_transactions_by_app",

                "transactions_by_state": "get_transactions_by_state",

                "amount_by_state": "get_amount_by_state",

                "transactions_by_category": "get_transactions_by_category",

                "status_distribution": "get_status_distribution"
            }

            if analysis_type not in analysis_functions:

                return {
                    "success": False,
                    "intent": intent,
                    "response_text": (
                        "Sorry, I couldn't understand that analysis "
                        "request. Please try asking in another way."
                    ),
                    "chart": None
                }

            # ---------------------------------------
            # EXECUTE DATA ANALYSIS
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
            # ---------------------------------------

            chart = None

            if chart_type != "none":

                chart = self.chart_service.create_chart(
                    result=result,
                    analysis_type=analysis_type,
                    chart_type=chart_type
                )

            # ---------------------------------------
            # GENERATE AI INSIGHT
            # ---------------------------------------

            prompt = f"""
You are ReeboTalks, an AI-powered data analysis assistant.

Answer using ONLY the actual analysis result below.

Rules:
1. Use simple English.
2. Explain the important insight clearly.
3. Include exact numbers.
4. Format large numbers with commas.
5. Use ₹ for Indian currency.
6. Never invent statistics.
7. Keep the response concise.

User question:
{user_query}

Analysis type:
{analysis_type}

Actual dataset result:
{json.dumps(result, default=str, ensure_ascii=False)}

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
        "What is UPI?",
        "Show me only successful transactions.",
        "How many transactions failed?",
        "Which UPI app has the highest number of transactions?"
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

            else:

                print("Result:", result)

        print("-------------------------------------------")

    print("\n========== TEST COMPLETED ==========\n")
