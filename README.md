# Autonomous Shipment Rerouting Agent

A lightweight multi-agent AI workflow for analysing logistics disruption
alerts, deciding whether rerouting is required, generating alternative
routes, selecting a route, and simulating autonomous reroute execution.

This project was built for the AI Researcher Take-Home Assessment.

## Problem Statement

Logistics disruptions such as road accidents, heavy rain, vehicle
breakdowns, flooded highways, and traffic congestion require fast
operational decisions.

The POC evaluates whether a closed-source frontier model and an
open-source model can drive the same agentic workflow and how their
complete execution trajectories differ.

## Models Evaluated

-   **Gemini 2.5 Flash** --- closed-source frontier model
-   **Qwen 3 32B via Groq** --- open-source model

## Technology Stack

-   Python
-   LangChain
-   Google Gemini
-   Groq / Qwen
-   Streamlit
-   Pandas
-   python-dotenv

## Architecture

``` text
Telemetry Alert
      |
      v
Alert Analyzer Agent
      |
      v
Reroute Required?
   |          |
   No         Yes
   |           |
   v           v
Stop      Route Planner Agent
                |
                v
          Decision Agent
                |
                v
       reroute_shipment Tool
                |
                v
       Trajectory Evaluation
```

### Agents

1.  **Alert Analyzer Agent**
    -   Identifies the disruption.
    -   Assigns severity.
    -   Decides whether rerouting is required.
2.  **Route Planner Agent**
    -   Generates exactly two alternative route candidates.
    -   Returns route, ETA, and estimated cost.
3.  **Decision Agent**
    -   Compares available routes.
    -   Selects the recommended route.
    -   Returns reason and confidence.
4.  **Reroute Tool**
    -   Simulates autonomous shipment reroute execution.
    -   Returns execution status.
    -   Workflow contains a simple retry mechanism.

## Trajectory-Based Evaluation

The project evaluates the full workflow trajectory instead of only the
final answer.

Recorded stages include:

-   Alert analysis
-   Reroute decision
-   Route planning
-   Final decision
-   Tool execution
-   Tool attempts
-   Error recovery flag
-   Workflow status
-   End-to-end execution time

The benchmark uses five manually labelled POC scenarios with an
`expected_reroute` reference decision.

## Benchmark Results

  Metric                                  Gemini 2.5 Flash   Qwen 3 32B
  ------------------------------------- ------------------ ------------
  Average latency on completed runs                18.96 s       6.15 s
  Completed workflows                                  3/5          5/5
  Workflow success rate                                60%         100%
  Decision accuracy on completed runs           100% (3/3)    80% (4/5)
  Infrastructure/API failures                            2            0

### Key Findings

-   Gemini matched the expected reroute decision on all completed runs.
-   Two Gemini runs failed because the free-tier API quota was
    exhausted. These were treated as infrastructure/API failures, not
    reasoning failures.
-   Qwen completed all five workflows and showed lower observed latency
    in the tested hosted setup.
-   Qwen unnecessarily rerouted SHP105, where a one-hour traffic
    congestion alert was labelled as `expected_reroute = false`.
-   Early Qwen responses contained `<think>` reasoning tags, which
    caused JSON parsing errors. A normalization layer was used before
    JSON parsing.
-   Latency is not a pure model-speed comparison because Qwen and Gemini
    were served through different inference providers.

## Project Structure

``` text
AI-Researcher-Assignment/
|
|-- app.py
|-- main.py
|-- benchmark.py
|-- agents.py
|-- workflow.py
|-- evaluation.py
|-- models.py
|-- prompts.py
|-- parser.py
|-- tools.py
|-- utils.py
|-- requirements.txt
|-- .env.example
|
|-- data/
|   `-- shipments.json
|
`-- outputs/
    |-- trajectories/
    |-- comparisons/
    `-- benchmarks/
```

## Setup Instructions

### 1. Clone the repository

``` bash
git clone https://github.com/PallaviTarke/AI-RESEARCHER.git
cd AI-Researcher-Assignment
```

### 2. Create a virtual environment

Windows:

``` bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

``` env
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
```

Do not commit the `.env` file.

### 5. Run the console workflow

``` bash
python main.py
```

### 6. Run the benchmark

``` bash
python benchmark.py
```

Generated benchmark files are stored in:

``` text
outputs/benchmarks/
```

### 7. Run the Streamlit UI

``` bash
streamlit run app.py
```

## Important POC Limitations

-   Route details, ETAs, and costs are model-generated and are not
    verified by a live Maps, traffic, carrier, or TMS API.
-   The `reroute_shipment` tool simulates execution rather than updating
    a real logistics platform.
-   The five expected reroute labels are manually defined POC reference
    decisions, not production logistics ground truth.
-   The benchmark sample is intentionally small.
-   Model confidence is self-reported and is not a calibrated
    probability.
-   Error recovery logic exists, but no baseline tool failure occurred,
    so empirical recovery success is not claimed.

## Production Recommendation

For production, I would use a hybrid architecture:

1.  Use the LLM for alert interpretation and workflow orchestration.
2.  Retrieve routes, traffic, cost, and carrier data from verified APIs.
3.  Add deterministic business-policy guardrails before high-impact
    actions.
4.  Persist workflow state and checkpoints.
5.  Add post-action verification.
6.  Evaluate recovery using controlled failure injection.
7.  Escalate ambiguous or high-risk cases to a stronger model or human
    review.

For this use case, Qwen is promising because of workflow completion and
observed latency, but the SHP105 unnecessary reroute shows that
unrestricted model-driven execution is not yet sufficient.

## Decision Log: Use of AI Coding Assistants

AI coding assistance was used as permitted by the assessment.

### What I accepted

-   Suggestions for organizing the Python project into agents, workflow,
    evaluation, tools, and UI modules.
-   LangChain prompt-chain patterns.
-   Debugging suggestions for escaped JSON braces in `PromptTemplate`.
-   The idea of recording intermediate trajectory stages instead of
    evaluating only final output.
-   Suggestions for normalizing Qwen `<think>` tags before JSON parsing.
-   Documentation structuring and code readability improvements.

### What I rejected or intentionally avoided

-   **LangGraph:** I chose LangChain because I can explain and debug it
    more confidently, and the POC workflow is small and sequential.
-   **RAG:** The use case does not require retrieval from a private
    knowledge base. Adding RAG would increase complexity without solving
    the main evaluation problem.
-   **Vector database:** No embedding search or document retrieval is
    required.
-   **SQL/SQLite database:** The small benchmark uses JSON files and
    generated output files. A database was unnecessary for the 3--4 hour
    POC scope.
-   **Complex UI:** Streamlit was used only as a lightweight reviewer
    interface.
-   **Paid model services:** I used available free-tier APIs for the
    experiment.
-   **Artificial error-recovery success:** I did not intentionally force
    a fake tool failure and claim successful recovery. Retry logic is
    implemented, but recovery remains a future controlled experiment.

### Architectural decisions made by hand

-   Selected autonomous shipment rerouting as the business problem.
-   Selected Gemini as the closed-source model and Qwen as the
    open-source comparison.
-   Chose three specialized agents: alert analysis, route planning, and
    decision making.
-   Added a separate reroute execution tool to demonstrate autonomous
    action.
-   Defined the trajectory stages and benchmark metrics.
-   Added manually labelled expected reroute decisions for the five POC
    scenarios.
-   Separated workflow/API failures from model decision errors.
-   Classified Gemini quota exhaustion as an infrastructure failure
    rather than a reasoning failure.
-   Decided not to claim that generated routes are geographically
    verified.
-   Recommended a hybrid production architecture with verified tools and
    deterministic guardrails.

## Final Conclusion

Trajectory-based evaluation exposed differences that final-output
evaluation alone would miss. Gemini showed strong decision quality on
completed runs but experienced free-tier quota failures. Qwen completed
all benchmark workflows and was faster in the tested serving setup, but
made one unnecessary rerouting decision.

The open-source model is promising for this use case, but production
deployment should combine model orchestration with verified operational
tools, policy guardrails, state management, and post-action
verification.
