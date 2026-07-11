from langchain_core.tools import tool


@tool
def reroute_shipment(
    shipment_id: str,
    new_route: str
) -> dict:
    """
    Execute a shipment reroute by updating
    the shipment to the selected alternative route.
    """

    if not shipment_id:
        raise ValueError("Shipment ID is required")

    if not new_route:
        raise ValueError("New route is required")

    return {
        "shipment_id": shipment_id,
        "new_route": new_route,
        "status": "REROUTED",
        "execution_success": True
    }