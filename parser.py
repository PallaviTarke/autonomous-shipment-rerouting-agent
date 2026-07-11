import json
import re


def parse_llm_json(text: str):
    """
    Removes reasoning tags like <think>...</think>
    and converts the remaining JSON text into
    a Python dictionary.
    """

    # Remove Qwen reasoning
    text = re.sub(
        r"<think>.*?</think>",
        "",
        text,
        flags=re.DOTALL,
    )

    # Remove markdown code blocks
    text = text.replace("```json", "")
    text = text.replace("```", "")

    text = text.strip()

    return json.loads(text)