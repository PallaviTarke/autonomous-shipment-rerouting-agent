# from utils import load_shipments
# from workflow import ShipmentWorkflow
# from evaluation import TrajectoryEvaluator

# shipments = load_shipments()

# shipment = shipments[0]

# evaluator = TrajectoryEvaluator()

# print("=" * 70)
# print("Gemini Evaluation")
# print("=" * 70)

# gemini_workflow = ShipmentWorkflow("gemini")

# gemini_result = evaluator.evaluate(
#     gemini_workflow,
#     shipment
# )

# print(gemini_result)



from utils import load_shipments
from workflow import ShipmentWorkflow
from evaluation import TrajectoryEvaluator

shipments = load_shipments()

shipment = shipments[0]

evaluator = TrajectoryEvaluator()

print("=" * 70)
print("Gemini")
print("=" * 70)

gemini = ShipmentWorkflow("gemini")

gemini_result = evaluator.evaluate(
    gemini,
    shipment,
    "gemini"
)

print(gemini_result)


print("\n" + "=" * 70)
print("Qwen")
print("=" * 70)

qwen = ShipmentWorkflow("qwen")

qwen_result = evaluator.evaluate(
    qwen,
    shipment,
    "qwen"
)

print(qwen_result)

comparison = evaluator.compare(
    gemini_result,
    qwen_result
)

print("\nComparison")
print(comparison)