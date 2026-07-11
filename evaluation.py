import json
import os
import time


class TrajectoryEvaluator:

    def evaluate(self, workflow, shipment, model_name):

        start = time.time()

        result = workflow.run(shipment)

        # print("\nDEBUG WORKFLOW RESULT:")
        # print(result)
        # print("RESULT KEYS:", result.keys())

        end = time.time()

        trajectory = {
            "model": model_name,
            "execution_time": round(end - start, 2),
            "alert_analysis": result["alert_analysis"],
            "route_planning": result["route_planning"],
            "decision": result["decision"],
            "tool_execution": result["tool_execution"]
        }

        os.makedirs(
            "outputs/trajectories",
            exist_ok=True
        )

        with open(
            f"outputs/trajectories/{model_name}.json",
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                trajectory,
                f,
                indent=4,
                ensure_ascii=False
            )

        return trajectory

    def compare(self, gemini, qwen):

        comparison = {
            "metrics": {

                "execution_time": {
                    "gemini": gemini["execution_time"],
                    "qwen": qwen["execution_time"]
                },

                "confidence": {
                    "gemini": gemini["decision"]["confidence"],
                    "qwen": qwen["decision"]["confidence"]
                },

                "reroute_required": {
                    "gemini": gemini[
                        "alert_analysis"
                    ]["reroute_required"],

                    "qwen": qwen[
                        "alert_analysis"
                    ]["reroute_required"]
                },

                "number_of_routes": {
                    "gemini": len(
                        gemini[
                            "route_planning"
                        ]["routes"]
                    ),

                    "qwen": len(
                        qwen[
                            "route_planning"
                        ]["routes"]
                    )
                },

                "tool_execution_success": {
                    "gemini": gemini[
                        "tool_execution"
                    ]["result"]["execution_success"],

                    "qwen": qwen[
                        "tool_execution"
                    ]["result"]["execution_success"]
                },

                "tool_attempts": {
                    "gemini": gemini[
                        "tool_execution"
                    ]["attempts"],

                    "qwen": qwen[
                        "tool_execution"
                    ]["attempts"]
                },

                "error_recovery": {
                    "gemini": gemini[
                        "tool_execution"
                    ]["recovered_from_error"],

                    "qwen": qwen[
                        "tool_execution"
                    ]["recovered_from_error"]
                }
            }
        }

        os.makedirs(
            "outputs/comparisons",
            exist_ok=True
        )

        with open(
            "outputs/comparisons/comparison.json",
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                comparison,
                f,
                indent=4,
                ensure_ascii=False
            )

        return comparison