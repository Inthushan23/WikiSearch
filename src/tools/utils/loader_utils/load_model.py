import os
from dotenv import load_dotenv
from huggingface_hub import login


load_dotenv()

hf_token = os.getenv("HF_TOKEN")
if hf_token:
    login(token=hf_token)


class LoadModel:
    def __init__(self):
        self.models = {}
        self._loader = None

    def _init_loader(self):
        if not self.__loader:
            from sentence_transformers import SentenceTransformer, CrossEncoder

            self._loader = {
                "encoder": SentenceTransformer,
                "cross-encoder": CrossEncoder,
            }

    # Return the model, load if not already loaded
    # type: encoder, cross-encoder
    def load_model(self, model_name: str, model_type: str):
        self._init_loader()

        if model_type not in self.loader:
            raise ValueError(f"Unknown model type: {model_type}")

        if model_name not in self.models:
            try:
                model = self.loader[model_type](model_name)
            except Exception as e:
                raise RuntimeError(f"Error when loading the model - {e}") from e
            self.models[model_name] = model

        return self.models[model_name]
