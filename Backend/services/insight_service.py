
from backend.data.loader import load_dataset
from backend.services.query_parser import QueryParser
from backend.services.analysis_engine import AnalysisEngine
from backend.services.chart_service import ChartService


class InsightService:

    def __init__(self):
        self.df = load_dataset()
        self.parser = QueryParser()
        self.engine = AnalysisEngine(self.df)
        self.chart_service = ChartService()

    def process_query(self, user_query):

        parsed_query = self.parser.parse_query(user_query)

        if not parsed_query["is_supported"]:
            return {
                "success": False,
                "message": "Sorry, I can only answer questions related to UPI transaction data."
            }

        analysis_type = parsed_query["analysis_type"]

        analysis_functions = {
            "total_transactions": self.engine.get_total_transactions,
            "total_amount": self.engine.get_total_amount,
            "success_rate": self.engine.get_success_rate,
            "average_amount": self.engine.get_average_transaction_amount,
            "transactions_by_app": self.engine.get_transactions_by_app,
            "transactions_by_state": self.engine.get_transactions_by_state,
            "amount_by_state": self.engine.get_amount_by_state,
            "transactions_by_category": self.engine.get_transactions_by_category,
            "status_distribution": self.engine.get_status_distribution
        }

        function = analysis_functions.get(analysis_type)

        if function is None:
            return {
                "success": False,
                "message": "Unsupported analysis request."
            }

        result = function()

        chart = self.chart_service.create_chart(
            chart_type=parsed_query["chart_type"],
            analysis_type=analysis_type,
            result=result
        )

        return {
            "success": True,
            "question": user_query,
            "analysis_type": analysis_type,
            "result": result,
            "chart": chart
        }


if __name__ == "__main__":

    import json

    print("\n========== REEBOTALKS INSIGHT SERVICE TEST ==========\n")

    service = InsightService()

    queries = [
        "Which UPI app has the highest number of transactions?",
        "What is the total transaction amount?",
        "Which state generated the highest transaction amount?"
    ]

    for query in queries:

        print("\nUser:", query)

        response = service.process_query(query)

        print("Success:", response["success"])
        print("Analysis Type:", response["analysis_type"])
        print("Result:", response["result"])

        if response["chart"]:
            print("Chart generated:", True)
            print("Chart type:", response["chart"]["data"][0]["type"])
        else:
            print("Chart generated:", False)

    print("\n========== TEST COMPLETED ==========\n")
