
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
            "status_distribution",
            "daily_transactions",
            "hourly_transactions",
            "transaction_amount_distribution",
            "amount_vs_risk_scatter",
            "amount_distribution_by_app",
            "transactions_by_day_and_hour"
        }

        self.allowed_chart_types = {
            "bar",
            "horizontal_bar",
            "line",
            "area",
            "pie",
            "donut",
            "histogram",
            "scatter",
            "box",
            "heatmap",
            "none"
        }

        self.allowed_statuses = {
            "Success",
            "Failed",
            "Pending",
            "Refunded"
        }

    def parse_query(self, user_query):

        prompt = f"""
You are the AI query understanding engine of ReeboTalks.

ReeboTalks is an AI-powered conversational Exploratory
Data Analysis assistant focused on UPI transactions.

Understand the user's question and classify it.

AVAILABLE INTENTS:

1. general_chat
2. data_analysis
3. filtered_transactions

GENERAL CHAT:

Use general_chat for greetings, introductions,
general UPI explanations and unrelated questions.

Generate a helpful answer using your knowledge.

DATA ANALYSIS:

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
daily_transactions
hourly_transactions
transaction_amount_distribution
amount_vs_risk_scatter
amount_distribution_by_app
transactions_by_day_and_hour

CHART SELECTION:

Choose the most appropriate chart based on the question.

bar:
Category comparisons and transaction counts.

horizontal_bar:
Rankings and comparisons where category labels
are better displayed horizontally.

line:
Changes and trends over time.

area:
Transaction volume trends over time.

pie:
Proportions and distributions.

donut:
Proportions and distributions with a central hole.

histogram:
Distribution of numerical values such as transaction amounts.

scatter:
Relationships between two numerical variables,
such as transaction amount and risk score.

box:
Distribution and spread of transaction amounts
across UPI apps.

heatmap:
Transaction activity across two dimensions,
such as weekday and hour.

none:
Numerical questions that do not request a chart.

ANALYSIS TYPE SELECTION:

- Daily transaction trends:
  daily_transactions

- Hourly transaction trends:
  hourly_transactions

- Transaction amount distribution:
  transaction_amount_distribution

- Amount versus risk score:
  amount_vs_risk_scatter

- Transaction amount comparison across UPI apps:
  amount_distribution_by_app

- Transaction activity by weekday and hour:
  transactions_by_day_and_hour

- UPI app transaction comparison:
  transactions_by_app

- State transaction comparison:
  transactions_by_state

- Transaction amount by state:
  amount_by_state

- Merchant category comparison:
  transactions_by_category

- Transaction status distribution:
  status_distribution

- Total transaction count:
  total_transactions

- Total transaction amount:
  total_amount

- Success rate:
  success_rate

- Average transaction amount:
  average_amount

FILTERED TRANSACTIONS:

Use filtered_transactions when the user requests
individual records or counts for one transaction status.

Supported statuses:
Success, Failed, Pending, Refunded.

Examples:

Show successful transactions:
status = Success, response_mode = records

How many transactions failed?
status = Failed, response_mode = count

List pending transactions:
status = Pending, response_mode = records

IMPORTANT RULES:

- Individual transaction records mean filtered_transactions.
- Counting one particular status means filtered_transactions.
- Comparing all statuses means data_analysis.
- Never invent analysis types or transaction statuses.
- Do not invent dataset statistics.
- Do not create charts for ordinary numerical questions.
- If the user explicitly requests a chart, choose an appropriate chart.
- filtered_transactions must always use chart_type none.
- Use only analysis types supported above.
- If the user asks for a visualization but does not specify
  its type, select the most suitable chart.

Return ONLY valid JSON.

Use this exact structure:

{{
    "intent": "general_chat",
    "analysis_type": null,
    "chart_type": "none",
    "filters": {{
        "status": null
    }},
    "response_mode": "answer",
    "answer": "AI-generated general answer",
    "reason": "Short explanation"
}}

For data_analysis and filtered_transactions,
answer can be an empty string.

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
                raise ValueError("Invalid intent returned by Groq.")

            analysis_type = result.get("analysis_type")

            chart_type = result.get("chart_type", "none")

            if chart_type not in self.allowed_chart_types:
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

            answer = result.get("answer", "")

            if not isinstance(answer, str):
                answer = ""

            # GENERAL CHAT
            if intent == "general_chat":

                analysis_type = None
                chart_type = "none"
                status = None
                response_mode = "answer"

                if not answer.strip():
                    raise ValueError(
                        "Groq did not generate a general chat answer."
                    )

            # FILTERED TRANSACTIONS
            elif intent == "filtered_transactions":

                analysis_type = "filtered_transactions"
                chart_type = "none"

                if status is None:
                    raise ValueError(
                        "Missing or invalid transaction status."
                    )

                if response_mode == "answer":
                    response_mode = "records"

            # DATA ANALYSIS
            elif intent == "data_analysis":

                if analysis_type not in self.allowed_analysis_types:
                    raise ValueError(
                        "Invalid analysis type returned by Groq."
                    )

                status = None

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
                "answer": answer,
                "is_supported": True,
                "reason": str(result.get("reason", ""))
            }

        except (
            json.JSONDecodeError,
            ValueError,
            TypeError,
            AttributeError,
            IndexError
        ) as error:

            print("Query Parser Error:", str(error))

            raise ValueError(
                "Groq returned an invalid query classification."
            ) from error


if __name__ == "__main__":

    print("\n========== REEBOTALKS QUERY PARSER TEST ==========\n")

    parser = QueryParser()

    test_queries = [
        "Create a bar chart of transactions by UPI app.",
        "Show daily transaction trends using a line graph.",
        "Visualize hourly transactions.",
        "Create a histogram of transaction amounts.",
        "Show transaction amount versus risk score as a scatter plot.",
        "Compare transaction amount distributions across UPI apps using a box plot.",
        "Create a heatmap of transactions by weekday and hour.",
        "Show transaction status distribution as a donut chart.",
        "What is the average transaction amount?",
        "Show successful transactions.",
        "What is the full form of UPI?"
    ]

    for query in test_queries:

        print("\nUser Question:", query)

        try:

            result = parser.parse_query(query)

            print(json.dumps(result, indent=4))

        except Exception as error:

            print("Test Error:", str(error))

    print("\n========== TEST COMPLETED ==========\n")
