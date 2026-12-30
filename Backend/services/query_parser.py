
import json
from backend.services.groq_service import GroqService


class QueryParser:

    def __init__(self):
        self.groq = GroqService()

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

    def parse_query(self, user_query):

        prompt = f"""
You are the query understanding engine of ReeboTalks,
an AI-powered UPI transaction analysis application.

Your job is to understand the user's question and convert
it into a structured JSON analysis instruction.

Available analysis types:

1. total_transactions
2. total_amount
3. success_rate
4. average_amount
5. transactions_by_app
6. transactions_by_state
7. amount_by_state
8. transactions_by_category
9. status_distribution

Rules:
- Select only one analysis type from the list.
- Do not calculate any values.
- Do not invent dataset information.
- If the question is unrelated or unsupported, use "unsupported".
- Select a suitable chart type: bar, pie, or none.
- Return only valid JSON without Markdown.

Required JSON format:

{{
    "analysis_type": "analysis_type_here",
    "chart_type": "bar",
    "is_supported": true,
    "reason": "Short explanation"
}}

User question: {user_query}
"""

        response = self.groq.generate_response(
            prompt,
            temperature=0
        )

        try:
            result = json.loads(response.strip())

            analysis_type = result.get("analysis_type")
            is_supported = result.get("is_supported", False)

            if analysis_type not in self.allowed_analysis_types:
                is_supported = False

            if not isinstance(is_supported, bool):
                is_supported = False

            chart_type = result.get("chart_type", "none")

            if chart_type not in {"bar", "pie", "none"}:
                chart_type = "none"

            return {
                "analysis_type": analysis_type,
                "chart_type": chart_type,
                "is_supported": is_supported,
                "reason": str(result.get("reason", ""))
            }

        except (json.JSONDecodeError, AttributeError, TypeError):
            return {
                "analysis_type": None,
                "chart_type": "none",
                "is_supported": False,
                "reason": "Unable to understand the query."
            }


if __name__ == "__main__":

    print("\n========== REEBOTALKS QUERY PARSER TEST ==========\n")

    parser = QueryParser()

    test_queries = [
        "Which UPI app has the highest number of transactions?",
        "What is the total transaction amount?",
        "Show me the transaction success rate.",
        "Which state generated the highest transaction amount?",
        "Tell me a joke."
    ]

    for query in test_queries:

        print("\nUser Question:", query)

        result = parser.parse_query(query)

        print("Parsed Result:")
        print(json.dumps(result, indent=4))

    print("\n========== TEST COMPLETED ==========\n")
