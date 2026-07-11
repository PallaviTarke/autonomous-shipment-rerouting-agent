import json


def load_shipments():

    with open("data/shipments.json", "r") as file:

        return json.load(file)