from transformers import AutoModelForCausalLM, AutoTokenizer
import torch


class QwenClient:

    def __init__(self):

        self.model_name = "Qwen/Qwen3-8B"

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name
        )

        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype="auto",
            device_map="auto"
        )

    def generate(
        self,
        prompt: str,
        max_new_tokens: int = 4096,
        enable_thinking: bool = False
    ):

        messages = [
            {
                "role": "user",
                "content": prompt
            }
        ]

        text = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=enable_thinking
        )

        model_inputs = self.tokenizer(
            [text],
            return_tensors="pt"
        ).to(self.model.device)

        generated_ids = self.model.generate(
            **model_inputs,
            max_new_tokens=max_new_tokens
        )

        output_ids = generated_ids[0][
            len(model_inputs.input_ids[0]):]
        
        return self.tokenizer.decode(
            output_ids,
            skip_special_tokens=True
        )