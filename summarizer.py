# Load model directly
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

tokenizer = AutoTokenizer.from_pretrained("google/flan-t5-base")
model = AutoModelForSeq2SeqLM.from_pretrained("google/flan-t5-base")

def summarize_text(text, max_length=150, min_length=50):
    inputs = tokenizer("summarize: " + text, return_tensors="pt", truncation=True)
    outputs = model.generate(
        **inputs,
        max_length = max_length,
        min_length = min_length,
        do_sample = False
    )
    summary = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return summary

text = "PDF text"
print(summarize_text(text))