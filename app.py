import pandas as pd
import streamlit as st

from evaluation import TrajectoryEvaluator
from utils import load_shipments
from workflow import ShipmentWorkflow


st.set_page_config(
    page_title="Autonomous Shipment Rerouting",
    page_icon="🚚",
    layout="wide"
)


st.title("🚚 Autonomous Shipment Rerouting")

st.write(
    "AI-powered multi-agent workflow for analyzing logistics "
    "disruptions and autonomously selecting an alternative route."
)


shipments = load_shipments()

shipment_ids = [
    shipment["shipment_id"]
    for shipment in shipments
]


selected_shipment_id = st.selectbox(
    "Select Shipment",
    shipment_ids
)


selected_shipment = next(
    shipment
    for shipment in shipments
    if shipment["shipment_id"] == selected_shipment_id
)


st.subheader("Shipment Telemetry Alert")

st.json(selected_shipment)


model_option = st.radio(
    "Select Evaluation Mode",
    [
        "Gemini",
        "Qwen",
        "Compare Both Models"
    ]
)


if st.button("Analyze Shipment"):

    evaluator = TrajectoryEvaluator()

    if model_option == "Gemini":

        with st.spinner("Running Gemini workflow..."):

            workflow = ShipmentWorkflow("gemini")

            result = evaluator.evaluate(
                workflow,
                selected_shipment,
                "gemini"
            )

        st.success("Workflow completed")

        st.subheader("Alert Analysis")
        st.json(result["alert_analysis"])

        st.subheader("Alternative Routes")
        st.json(result["route_planning"])

        st.subheader("Final Decision")
        st.json(result["decision"])

        st.subheader("Autonomous Reroute Execution")
        st.json(result["tool_execution"])

        st.metric(
            "Execution Time",
            f'{result["execution_time"]} seconds'
        )


    elif model_option == "Qwen":

        with st.spinner("Running Qwen workflow..."):

            workflow = ShipmentWorkflow("qwen")

            result = evaluator.evaluate(
                workflow,
                selected_shipment,
                "qwen"
            )

        st.success("Workflow completed")

        st.subheader("Alert Analysis")
        st.json(result["alert_analysis"])

        st.subheader("Alternative Routes")
        st.json(result["route_planning"])

        st.subheader("Final Decision")
        st.json(result["decision"])

        st.subheader("Autonomous Reroute Execution")
        st.json(result["tool_execution"])

        st.metric(
            "Execution Time",
            f'{result["execution_time"]} seconds'
        )


    else:

        with st.spinner("Running Gemini workflow..."):

            gemini_workflow = ShipmentWorkflow("gemini")

            gemini_result = evaluator.evaluate(
                gemini_workflow,
                selected_shipment,
                "gemini"
            )


        with st.spinner("Running Qwen workflow..."):

            qwen_workflow = ShipmentWorkflow("qwen")

            qwen_result = evaluator.evaluate(
                qwen_workflow,
                selected_shipment,
                "qwen"
            )


        comparison = evaluator.compare(
            gemini_result,
            qwen_result
        )


        st.success("Model comparison completed")

        st.subheader("Trajectory Evaluation")

        metrics = comparison["metrics"]

        comparison_data = {
            "Metric": [
                "Execution Time",
                "Confidence",
                "Reroute Required",
                "Routes Generated",
                "Tool Execution",
                "Tool Attempts",
                "Error Recovery"
            ],
           

            "Gemini": [
                metrics["execution_time"]["gemini"],
                metrics["confidence"]["gemini"],
                metrics["reroute_required"]["gemini"],
                metrics["number_of_routes"]["gemini"],
                metrics["tool_execution_success"]["gemini"],
                metrics["tool_attempts"]["gemini"],
                metrics["error_recovery"]["gemini"]
            ],

            "Qwen": [
                metrics["execution_time"]["qwen"],
                metrics["confidence"]["qwen"],
                metrics["reroute_required"]["qwen"],
                metrics["number_of_routes"]["qwen"],
                metrics["tool_execution_success"]["qwen"],
                metrics["tool_attempts"]["qwen"],
                metrics["error_recovery"]["qwen"]
            ]
        }


        dataframe = pd.DataFrame(comparison_data)

        st.dataframe(
            dataframe,
            use_container_width=True
        )


        col1, col2 = st.columns(2)


        with col1:

            st.subheader("Gemini Trajectory")

            st.write("Alert Analysis")
            st.json(gemini_result["alert_analysis"])

            st.write("Route Planning")
            st.json(gemini_result["route_planning"])

            st.write("Decision")
            st.json(gemini_result["decision"])

            st.write("Tool Execution")
            st.json(gemini_result["tool_execution"])


        with col2:

            st.subheader("Qwen Trajectory")

            st.write("Alert Analysis")
            st.json(qwen_result["alert_analysis"])

            st.write("Route Planning")
            st.json(qwen_result["route_planning"])

            st.write("Decision")
            st.json(qwen_result["decision"])

            st.write("Tool Execution")
            st.json(qwen_result["tool_execution"])