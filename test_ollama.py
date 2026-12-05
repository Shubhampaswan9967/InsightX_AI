
from modules.ollama_client import ask_ollama

print("Connecting to local AI...")

question = """
You are a business data analyst.
Explain what Total Revenue means
in simple language with one example.
"""

answer = ask_ollama(question)

print("\nAI RESPONSE:")
print(answer)
