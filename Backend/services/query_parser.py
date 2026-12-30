
import json

from backend.services.groq_service import GroqService


class QueryParser:

    def __init__(self):

        self.groq = GroqService()

        self.allowed_intents = {
            "general_chat",
            "data_analysis",
            "filtered_transactions"
        }

        self.allowed_analysis_types = {
            "total_transactions",
            "total_amount",
            "success_rate",
            "average_amount",
            "transactions_by_app",
            "transactions_by_state",
            "amount_by_state",
            "transactions_by_category",
            "status_distribution"
        }

        self.allowed_statuses = {
            "Success",
            "Failed",
            "Pending",
            "Refunded"
        }

    def parse_query(self, user_query):

        prompt = f"""
You are the NLP query understanding engine of ReeboTalks.

ReeboTalks can:
- Chat normally with users.
- Explain UPI and digital payments.
- Analyze UPI transaction datasets.
- Filter transactions by status.

Classify the user's question into exactly one of these intents:

1. general_chat
2. data_analysis
3. filtered_transactions

GENERAL CHAT:

Use general_chat for:
- Greetings and introductions.
- What is UPI?
- What can ReeboTalks do?
- General explanations and conversations.

Set analysis_type to null.
Set chart_type to none.
Set response_mode to answer.

DATA ANALYSIS:

Use data_analysis for questions involving:
- Total transactions.
- Total transaction amount.
- Success rate.
- Average transaction amount.
- Transactions by UPI app.
- Transactions by state.
- Transaction amount by state.
- Transactions by merchant category.
- Transaction status distribution.

Available analysis types:

total_transactions
total_amount
success_rate
average_amount
transactions_by_app
transactions_by_state
amount_by_state
transactions_by_category
status_distribution

FILTERED TRANSACTIONS:

Use filtered_transactions when the user wants
to see or count transactions having a particular status.

Supported statuses:
Success, Failed, Pending, Refunded.

Examples:

"Show me only successful transactions."
intent = filtered_transactions
status = Success
response_mode = records

"Show failed transactions."
intent = filtered_transactions
status = Failed
response_mode = records

"How many transactions failed?"
intent = filtered_transactions
status = Failed
response_mode = count

"Count successful transactions."
intent = filtered_transactions
status = Success
response_mode = count

"List pending transactions."
intent = filtered_transactions
status = Pending
response_mode = records

IMPORTANT RULES:

- Showing individual records means filtered_transactions.
- Counting one particular status means filtered_transactions.
- Comparing all transaction statuses means data_analysis
  with analysis_type = status_distribution.
- Never classify a single-status filter as status_distribution.
- Never classify a normal greeting as data_analysis.
- Do not invent a status.

CHART RULES:

- Use bar for category comparisons.
- Use pie for distributions.
- Use none when no chart is needed.
- filtered_transactions should always use none.

Return ONLY valid JSON in this format:

{{
    "intent": "general_chat",
    "analysis_type": null,
    "chart_type": "none",
    "filters": {{
        "status": null
    }},
    "response_mode": "answer",
    "is_supported": true,
    "reason": "Short explanation"
}}

User question:
{user_query}
"""

        response = self.groq.generate_response(
            prompt,
            temperature=0
        )

        try:

            cleaned = response.strip()

            if cleaned.startswith("```"):

                cleaned = cleaned.split("\n", 1)[1]
                cleaned = cleaned.rsplit("```", 1)[0].strip()

            result = json.loads(cleaned)

            intent = result.get("intent")

            if intent not in self.allowed_intents:

                raise ValueError("Invalid intent")

            analysis_type = result.get("analysis_type")

            chart_type = result.get("chart_type", "none")

            if chart_type not in {"bar", "pie", "none"}:

                chart_type = "none"

            filters = result.get("filters") or {}

            status = filters.get("status")

            if status not in self.allowed_statuses:

                status = None

            response_mode = result.get(
                "response_mode",
                "answer"
            )

            if response_mode not in {"answer", "count", "records"}:

                response_mode = "answer"

            # ---------------------------------------
            # VALIDATE GENERAL CHAT
            # ---------------------------------------

            if intent == "general_chat":

                analysis_type = None
                chart_type = "none"
                status = None
                response_mode = "answer"

            # ---------------------------------------
            # VALIDATE FILTERED TRANSACTIONS
            # ---------------------------------------

            elif intent == "filtered_transactions":

                analysis_type = "filtered_transactions"
                chart_type = "none"

                if status is None:

                    raise ValueError("Missing or invalid transaction status")

                if response_mode == "answer":

                    response_mode = "records"

            # ---------------------------------------
            # VALIDATE DATA ANALYSIS
            # ---------------------------------------

            elif intent == "data_analysis":

                if analysis_type not in self.allowed_analysis_types:

                    raise ValueError("Invalid analysis type")

                status = None

                if analysis_type == "status_distribution":

                    chart_type = (
                        chart_type
                        if chart_type in {"bar", "pie"}
                        else "pie"
                    )

                if response_mode not in {"answer", "count"}:

                    response_mode = "answer"

            return {

                "intent": intent,

                "analysis_type": analysis_type,

                "chart_type": chart_type,

                "filters": {
                    "status": status
                },

                "response_mode": response_mode,

                "is_supported": True,

                "reason": str(
                    result.get("reason", "")
                )
            }

        
        except (
            json.JSONDecodeError,
            ValueError,
            TypeError,
            AttributeError,
            IndexError
        ):

            # ---------------------------------------
            # RULE-BASED FALLBACK
            # ---------------------------------------

            query = user_query.lower()

            # UPI app transaction comparison
            if (
                "app" in query
                and (
                    "transaction" in query
                    or "payment" in query
                )
            ):

                return {
                    "intent": "data_analysis",
                    "analysis_type": "transactions_by_app",
                    "chart_type": "bar",
                    "filters": {"status": None},
                    "response_mode": "answer",
                    "is_supported": True,
                    "reason": "Rule-based UPI app analysis."
                }

            # General conversation fallback
            return {
                "intent": "general_chat",
                "analysis_type": None,
                "chart_type": "none",
                "filters": {"status": None},
                "response_mode": "answer",
                "is_supported": True,
                "reason": "Using general conversation mode."
            }


            return {

                "intent": "general_chat",

                "analysis_type": None,

                "chart_type": "none",

                "filters": {
                    "status": None
                },

                "response_mode": "answer",

                "is_supported": True,

                "reason": "Using general conversation mode."
            }


# ===========================================
# TESTING
# ===========================================

if __name__ == "__main__":

    print("\n========== REEBOTALKS QUERY PARSER TEST ==========\n")

    parser = QueryParser()

    test_queries = [

        "Hello!",

        "What do you do?",

        "What is UPI?",

        "Which UPI app has the highest number of transactions?",

        "Show me only successful transactions.",

        "How many transactions failed?",

        "Show the complete transaction status distribution."

    ]

    for query in test_queries:

        print("\nUser Question:", query)

        result = parser.parse_query(query)

        print(json.dumps(result, indent=4))

    print("\n========== TEST COMPLETED ==========\n")
