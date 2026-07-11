from agents import (
    AlertAnalyzerAgent,
    RoutePlannerAgent,
    DecisionAgent
)

from tools import reroute_shipment


class ShipmentWorkflow:

    def __init__(self, model_name):

        self.alert_agent = AlertAnalyzerAgent(model_name)
        self.route_agent = RoutePlannerAgent(model_name)
        self.decision_agent = DecisionAgent(model_name)

    def execute_reroute(
        self,
        shipment,
        decision,
        max_retries=1
    ):

        attempts = 0
        last_error = None

        while attempts <= max_retries:

            attempts += 1

            try:

                result = reroute_shipment.invoke(
                    {
                        "shipment_id": shipment["shipment_id"],
                        "new_route": decision["recommended_route"]
                    }
                )

                return {
                    "tool_name": "reroute_shipment",
                    "attempts": attempts,
                    "recovered_from_error": attempts > 1,
                    "result": result
                }

            except Exception as error:

                last_error = str(error)

        return {
            "tool_name": "reroute_shipment",
            "attempts": attempts,
            "recovered_from_error": False,
            "result": {
                "execution_success": False,
                "error": last_error
            }
        }

    def run(self, shipment):

        # Step 1: Analyze alert
        alert_result = self.alert_agent.run(shipment)

        # Stop workflow if rerouting is not required
        if not alert_result["reroute_required"]:

            return {
                "alert_analysis": alert_result,
                "route_planning": None,
                "decision": None,
                "tool_execution": None
            }

        # Step 2: Generate routes
        route_result = self.route_agent.run(shipment)

        # Step 3: Select best route
        decision_result = self.decision_agent.run(
            route_result
        )

        # Step 4: Execute reroute
        tool_result = self.execute_reroute(
            shipment,
            decision_result
        )

        return {
            "alert_analysis": alert_result,
            "route_planning": route_result,
            "decision": decision_result,
            "tool_execution": tool_result
        }