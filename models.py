from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

from config import GOOGLE_API_KEY, GROQ_API_KEY


class ModelFactory:

    @staticmethod
    def get_model(model_name):

        if model_name == "gemini":

            return ChatGoogleGenerativeAI(
                model="gemini-2.5-flash",
                google_api_key=GOOGLE_API_KEY,
                temperature=0
            )

        elif model_name == "qwen":

            return ChatGroq(
                model="qwen/qwen3-32b",
                groq_api_key=GROQ_API_KEY,
                temperature=0
            )

        else:

            raise ValueError(f"Unsupported model: {model_name}")