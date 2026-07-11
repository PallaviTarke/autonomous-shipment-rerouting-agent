from langchain_core.prompts import PromptTemplate
from parser import parse_llm_json
# from langchain_core.output_parsers import JsonOutputParser

from prompts import (
    ALERT_ANALYZER_PROMPT,
    ROUTE_PLANNER_PROMPT,
    DECISION_AGENT_PROMPT,
)

from models import ModelFactory

class AlertAnalyzerAgent:

    def __init__(self, model_name):

        self.llm = ModelFactory.get_model(model_name)

        self.prompt = PromptTemplate(
            template=ALERT_ANALYZER_PROMPT + "\n\nShipment:\n{shipment}",
            input_variables=["shipment"],
        )

        self.chain = self.prompt | self.llm

    def run(self, shipment):

        response = self.chain.invoke(
            {
                "shipment": shipment
            }
        )

        return parse_llm_json(response.content)
    

class RoutePlannerAgent:

    def __init__(self, model_name):

        self.llm = ModelFactory.get_model(model_name)

        self.prompt = PromptTemplate(
            template=ROUTE_PLANNER_PROMPT + "\n\nShipment:\n{shipment}",
            input_variables=["shipment"],
        )

        self.chain = self.prompt | self.llm

    def run(self, shipment):

        response = self.chain.invoke(
            {
                "shipment": shipment
            }
        )

        return parse_llm_json(response.content)
    

class DecisionAgent:

    def __init__(self, model_name):

        self.llm = ModelFactory.get_model(model_name)

        self.prompt = PromptTemplate(
            template=DECISION_AGENT_PROMPT + "\n\nRoutes:\n{routes}",
            input_variables=["routes"],
        )

        self.chain = self.prompt | self.llm

    def run(self, routes):

        response = self.chain.invoke(
            {
                "routes": routes
            }
        )

        return parse_llm_json(response.content)