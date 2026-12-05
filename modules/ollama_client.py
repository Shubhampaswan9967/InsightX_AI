
# import requests

# from modules.multi_table_context import build_table_context
# from modules.multi_table_qa import build_business_question_prompt
# from modules.analysis_engine import analyze_business_question


# OLLAMA_URL = "http://localhost:11434/api/chat"
# MODEL_NAME = "llama3.2"


# def ask_ollama(prompt):

#     try:

#         response = requests.post(
#             OLLAMA_URL,
#             json={
#                 "model": MODEL_NAME,
#                 "messages": [
#                     {
#                         "role": "user",
#                         "content": prompt
#                     }
#                 ],
#                 "stream": False
#             },
#             timeout=180
#         )

#         response.raise_for_status()

#         result = response.json()

#         return result["message"]["content"]

#     except requests.exceptions.ConnectionError:

#         return "Ollama connection failed. Start Ollama and try again."

#     except requests.exceptions.Timeout:

#         return "AI response timed out. Please try again."

#     except Exception as e:

#         return f"AI Error: {str(e)}"


# def ask_multi_table_ai(question, tables, relationships=None):

#     # Actual calculation Pandas se hogi.
#     calculation = analyze_business_question(
#         tables,
#         question,
#         relationships or []
#     )

#     if not calculation["supported"]:
#         return calculation["answer"]

#     # Actual result ko AI ko explanation ke liye do.
#     prompt = f"""
# You are a professional business data analyst.

# The following result was calculated directly from the uploaded data
# using Python Pandas.

# USER QUESTION:
# {question}

# VERIFIED CALCULATION RESULT:
# {calculation["answer"]}

# INSTRUCTIONS:
# 1. Explain the result in simple professional language.
# 2. Do not change any calculated number.
# 3. Do not invent additional numbers.
# 4. Do not claim that an unsupported join was performed.
# 5. Explain the business meaning.
# 6. Give one practical recommendation if appropriate.
# 7. If the result is a table, explain its important pattern.
# 8. Clearly mention when information is insufficient.

# Return:
# - Direct Answer
# - Analysis
# - Business Insight
# - Recommendation
# """

#     return ask_ollama(prompt)



import requests

from modules.business_qa_engine import calculate_business_answer


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2"


def get_ollama_status():
    """Check whether the local Ollama service is reachable."""
    try:
        response = requests.get(
            "http://localhost:11434/api/tags",
            timeout=5
        )
        response.raise_for_status()

        models = response.json().get("models", [])

        model_names = [
            item.get("name", "")
            for item in models
        ]

        return {
            "connected": True,
            "model_available": any(
                name == MODEL_NAME or name.startswith(MODEL_NAME + ":")
                for name in model_names
            ),
            "models": model_names
        }

    except requests.RequestException as exc:
        return {
            "connected": False,
            "model_available": False,
            "models": [],
            "error": str(exc)
        }


def ask_ollama(prompt):
    """Send a prompt to the local Ollama model."""
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are a careful professional business analyst. "
                            "Use only the verified facts supplied in the prompt. "
                            "Never invent numbers or claim calculations that "
                            "were not performed."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": False,
                "options": {
                    "temperature": 0.1
                }
            },
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        return result["message"]["content"].strip()

    except requests.exceptions.ConnectionError:
        return None

    except requests.exceptions.Timeout:
        return None

    except (requests.RequestException, KeyError, ValueError):
        return None


def ask_multi_table_ai(question, tables, relationships=None):
    """
    1. Calculate using deterministic Pandas logic.
    2. Ask Ollama only to explain verified calculation output.
    3. Fall back to deterministic result if Ollama is unavailable.
    """

    calculation = calculate_business_answer(
        tables,
        question,
        relationships or []
    )

    # Unsupported question: never ask AI to guess a result.
    if not calculation.get("supported"):
        return calculation["answer"]

    verified_result = calculation["answer"]

    prompt = f"""
You are an experienced business data analyst.

A Python calculation engine has already processed the user's data.
Your task is only to explain the verified result.

USER QUESTION:
{question}

VERIFIED RESULT:
{verified_result}

STRICT RULES:
1. Do not change any number.
2. Do not invent facts, values, percentages, or trends.
3. Do not claim that a calculation was performed if it is not shown.
4. If the result is insufficient, clearly say so.
5. Explain in simple, professional language.
6. Separate facts from recommendations.
7. Do not claim correlation or causation without evidence.

Use these headings:

### Direct Answer
Answer the user's question directly.

### Analysis
Explain the verified result.

### Business Insight
Explain what the result may mean for the business.
Do not claim unsupported causes.

### Recommendation
Give a practical next step, if appropriate.
"""

    ai_explanation = ask_ollama(prompt)

    if not ai_explanation:
        return (
            "### Verified Calculation\n"
            "Local AI explanation is unavailable. "
            "Showing the result calculated by Python instead.\n\n"
            + verified_result
        )

    return (
        "### AI Business Analysis\n"
        + ai_explanation
        + "\n\n---\n"
        "### Verified Python Calculation\n"
        + verified_result
    )
