from transformers import pipeline

# /// Small default. Later we can swap to TinyLlama/Mistral/Phi
MODEL_NAME = "gpt2"

_llm = None

def get_llm():
    global _llm
    if _llm is None:
        _llm = pipeline("text-generation", model=MODEL_NAME)
    return _llm

def generate_answer(prompt: str, max_new_tokens: int = 120) -> str:
    llm = get_llm()
    out = llm(prompt, max_new_tokens=max_new_tokens, do_sample=True, temperature=0.7)
    text = out[0]["generated_text"]
    # /// return only the new completion part
    if text.startswith(prompt):
        return text[len(prompt):].strip()
    return text.strip()
