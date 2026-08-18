from openai import OpenAI

client = OpenAI()

response = client.responses.create(
    model="gpt-5-mini",
    input="Explain what an AI agent is in one sentence."
)

print(response.output_text)