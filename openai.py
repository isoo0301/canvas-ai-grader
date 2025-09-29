from openai import OpenAI

client = OpenAI()

response = client.responses.create(
    model=""
)

def summarize_text(text):
    response = client.chat.completions.create(
        model="gpt"
    )