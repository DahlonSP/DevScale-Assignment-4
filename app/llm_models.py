import os

from agents.extensions.models.any_llm_model import AnyLLMModel
from dotenv import load_dotenv

load_dotenv()

model = AnyLLMModel(
    api_key=os.environ["SUMOPOD_API_KEY"],
    base_url=os.environ["SUMOPOD_BASE_URL"],
    model="openai/glm-5.1",
)