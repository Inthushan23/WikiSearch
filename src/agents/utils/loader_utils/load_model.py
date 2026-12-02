import os
from dotenv import load_dotenv
from huggingface_hub import login
from sentence_transformers import SentenceTransformer

load_dotenv()

hf_token = os.getenv("HF_TOKEN")
if hf_token:
    login(token=hf_token)


class LoadModel:
    def __init__(self):
        self.models = {}

    # Return the model, load if not already loaded
    def load_model(self, model_name: str):
        if model_name not in self.models.keys():
            try:
                model = SentenceTransformer(model_name)
            except Exception as e:
                print(f"Error when loading the model - {e}")
            self.models[model_name] = model

        return self.models[model_name]
