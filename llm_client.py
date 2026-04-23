import os
import logging
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
import torch

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMClient:
    """
    Client for running a local LLM on Hugging Face Spaces (CPU tier).
    Uses Qwen/Qwen3.5-0.5B-Instruct for low resource consumption.
    """
    def __init__(self, model_id: str = "Qwen/Qwen3.5-0.5B-Instruct"):
        self.model_id = model_id
        logger.info(f"Loading local model {self.model_id} on CPU...")

        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_id)
            # Load on CPU
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_id,
                device_map="cpu",
                torch_dtype=torch.float32
            )
            self.generator = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=-1 # Ensure CPU usage
            )
            logger.info("Model loaded successfully.")
        except Exception as e:
            logger.error(f"Error loading model {self.model_id}: {e}")
            raise

    def generate(self, prompt: str, max_new_tokens: int = 100) -> str:
        """
        Generate a response from the local LLM.
        """
        try:
            # Simple formatting for instruction-tuned model
            messages = [
                {"role": "system", "content": "You are a helpful AI assistant."},
                {"role": "user", "content": prompt}
            ]

            # Use tokenizer's chat template
            formatted_prompt = self.tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )

            output = self.generator(
                formatted_prompt,
                max_new_tokens=max_new_tokens,
                do_sample=True,
                temperature=0.7,
                return_full_text=False
            )
            return output[0]['generated_text'].strip()
        except Exception as e:
            logger.error(f"Generation error: {e}")
            return "I'm sorry, I encountered an error processing your request."

# Singleton instance
_llm_client = None

def get_llm_client():
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
