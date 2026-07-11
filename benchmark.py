import json
import os
import time

import pandas as pd

from utils import load_shipments
from workflow import ShipmentWorkflow


shipments = load_shipments()

benchmark_results = []


for shipment in shipments:

    shipment_id = shipment["shipment_id"]
    expected_reroute = shipment["expected_reroute"]

    print("\n" + "=" * 70)
    print(f"Testing Shipment: {shipment_id}")
    print("=" * 70)

    for model_name in ["gemini", "qwen"]:

        print(f"\nRunning {model_name.upper()}...")

        try:
            workflow = ShipmentWorkflow(model_name)

            start_time = time.time()

            result = workflow.run(shipment)

            execution_time = round(
                time.time() - start_time,
                2
            )

            alert_analysis = result["alert_analysis"]

            reroute_required = alert_analysis[
                "reroute_required"
            ]

            decision_correct = (
                reroute_required == expected_reroute
            )

            route_planning = result["route_planning"]
            decision = result["decision"]
            tool_execution = result["tool_execution"]

            if reroute_required:

                routes_generated = len(
                    route_planning["routes"]
                )

                confidence = decision["confidence"]

                tool_execution_success = (
                    tool_execution["result"][
                        "execution_success"
                    ]
                )

                tool_attempts = tool_execution["attempts"]

                error_recovery = tool_execution[
                    "recovered_from_error"
                ]

                workflow_status = "REROUTED"

            else:

                routes_generated = 0
                confidence = None
                tool_execution_success = None
                tool_attempts = 0
                error_recovery = False

                workflow_status = "NO_REROUTE"

            benchmark_results.append(
                {
                    "shipment_id": shipment_id,
                    "model": model_name,
                    "expected_reroute": expected_reroute,
                    "predicted_reroute": reroute_required,
                    "decision_correct": decision_correct,
                    "execution_time": execution_time,
                    "severity": alert_analysis["severity"],
                    "routes_generated": routes_generated,
                    "confidence": confidence,
                    "tool_execution_success":
                        tool_execution_success,
                    "tool_attempts": tool_attempts,
                    "error_recovery": error_recovery,
                    "workflow_status": workflow_status,
                    "workflow_success": True,
                    "error": None
                }
            )

            print(
                f"{model_name.upper()} completed "
                f"in {execution_time} seconds "
                f"[{workflow_status}]"
            )

            print(
                f"Expected Reroute: {expected_reroute} | "
                f"Predicted: {reroute_required} | "
                f"Correct: {decision_correct}"
            )

        except Exception as error:

            benchmark_results.append(
                {
                    "shipment_id": shipment_id,
                    "model": model_name,
                    "expected_reroute": expected_reroute,
                    "predicted_reroute": None,

                    # API/workflow failures are not
                    # counted as incorrect model decisions
                    "decision_correct": None,

                    "execution_time": None,
                    "severity": None,
                    "routes_generated": 0,
                    "confidence": None,
                    "tool_execution_success": None,
                    "tool_attempts": 0,
                    "error_recovery": False,
                    "workflow_status": "FAILED",
                    "workflow_success": False,
                    "error": str(error)
                }
            )

            print(
                f"{model_name.upper()} failed: {error}"
            )


os.makedirs(
    "outputs/benchmarks",
    exist_ok=True
)


with open(
    "outputs/benchmarks/benchmark_results.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        benchmark_results,
        file,
        indent=4,
        ensure_ascii=False
    )


dataframe = pd.DataFrame(benchmark_results)


dataframe.to_csv(
    "outputs/benchmarks/benchmark_results.csv",
    index=False
)


print("\n" + "=" * 70)
print("BENCHMARK SUMMARY")
print("=" * 70)


summary = dataframe.groupby("model").agg(
    average_execution_time=(
        "execution_time",
        "mean"
    ),
    workflow_success_rate=(
        "workflow_success",
        "mean"
    ),
    decision_accuracy_completed_runs=(
        "decision_correct",
        "mean"
    ),
    average_tool_attempts=(
        "tool_attempts",
        "mean"
    )
)


summary["workflow_success_rate"] *= 100

summary[
    "decision_accuracy_completed_runs"
] *= 100


print(summary)


summary.to_csv(
    "outputs/benchmarks/benchmark_summary.csv"
)


print("\nWorkflow Status Distribution")


status_distribution = pd.crosstab(
    dataframe["model"],
    dataframe["workflow_status"]
)


print(status_distribution)


status_distribution.to_csv(
    "outputs/benchmarks/workflow_status_distribution.csv"
)


print("\nBenchmark files generated successfully.")