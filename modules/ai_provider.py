
import os
import json
import requests


DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL = "llama3.2"

DEFAULT_OPENAI_URL = "https://api.openai.com/v1"
DEFAULT_OPENAI_MODEL = "gpt-4o-mini"

REQUEST_TIMEOUT = 90
MAX_PROMPT_LENGTH = 30000


class AIProviderError(Exception):
    """Raised when an AI provider cannot complete a request."""


def _clean_text(value):
    return str(value).strip() if value is not None else ""


def _validate_prompt(prompt):
    prompt = _clean_text(prompt)

    if not prompt:
        raise ValueError("Prompt cannot be empty.")

    if len(prompt) > MAX_PROMPT_LENGTH:
        raise ValueError(
            f"Prompt is too long. Maximum allowed length is "
            f"{MAX_PROMPT_LENGTH} characters."
        )

    return prompt


def _post_json(url, payload, headers=None, timeout=REQUEST_TIMEOUT):
    try:
        response = requests.post(
            url,
            json=payload,
            headers=headers or {},
            timeout=timeout
        )

        if response.status_code == 401:
            raise AIProviderError(
                "Authentication failed. Check your API key."
            )

        if response.status_code == 429:
            raise AIProviderError(
                "Rate limit or usage limit reached. "
                "Check your provider account."
            )

        if response.status_code >= 400:
            raise AIProviderError(
                f"Provider returned HTTP {response.status_code}: "
                f"{response.text[:500]}"
            )

        return response.json()

    except requests.exceptions.Timeout as exc:
        raise AIProviderError(
            "AI provider request timed out."
        ) from exc

    except requests.exceptions.ConnectionError as exc:
        raise AIProviderError(
            "Could not connect to the AI provider."
        ) from exc

    except requests.exceptions.RequestException as exc:
        raise AIProviderError(
            f"Network error: {exc}"
        ) from exc

    except ValueError as exc:
        raise AIProviderError(
            "Provider returned an invalid JSON response."
        ) from exc


def get_provider_status(
    provider="ollama",
    api_key=None,
    base_url=None,
    model=None
):
    """
    Check whether a provider is configured and reachable.
    Does not generate a response or consume model tokens.
    """

    provider = _clean_text(provider).lower()

    if provider == "ollama":
        base_url = (
            _clean_text(base_url)
            or os.getenv("OLLAMA_BASE_URL")
            or DEFAULT_OLLAMA_URL
        ).rstrip("/")

        try:
            response = requests.get(
                f"{base_url}/api/tags",
                timeout=5
            )

            if response.status_code != 200:
                return {
                    "available": False,
                    "provider": "ollama",
                    "message": "Ollama server returned an error."
                }

            data = response.json()
            models = [
                item.get("name", "")
                for item in data.get("models", [])
            ]

            selected_model = (
                _clean_text(model)
                or os.getenv("OLLAMA_MODEL")
                or DEFAULT_OLLAMA_MODEL
            )

            model_available = any(
                name == selected_model
                or name.startswith(selected_model + ":")
                for name in models
            )

            return {
                "available": True,
                "provider": "ollama",
                "model_available": model_available,
                "selected_model": selected_model,
                "installed_models": models,
                "message": (
                    "Ollama is running and model is installed."
                    if model_available
                    else f"Ollama is running, but {selected_model} "
                         "is not installed."
                )
            }

        except requests.exceptions.RequestException:
            return {
                "available": False,
                "provider": "ollama",
                "message": (
                    "Ollama is not reachable. Start Ollama first."
                )
            }

        except (ValueError, TypeError):
            return {
                "available": False,
                "provider": "ollama",
                "message": "Ollama returned an invalid response."
            }

    if provider == "openai":
        api_key = (
            _clean_text(api_key)
            or os.getenv("OPENAI_API_KEY", "")
        )

        if not api_key:
            return {
                "available": False,
                "provider": "openai",
                "message": "OpenAI API key is not configured."
            }

        return {
            "available": True,
            "provider": "openai",
            "model_available": True,
            "selected_model": (
                _clean_text(model) or DEFAULT_OPENAI_MODEL
            ),
            "message": (
                "OpenAI API key is configured. "
                "Connection will be checked when a request is sent."
            )
        }

    return {
        "available": False,
        "provider": provider,
        "message": "Unsupported AI provider."
    }


def generate_ai_response(
    prompt,
    provider="ollama",
    api_key=None,
    model=None,
    base_url=None,
    system_prompt=None,
    temperature=0.2,
    timeout=REQUEST_TIMEOUT
):
    """
    Generate a response using the selected provider.

    Supported providers:
    - ollama
    - openai
    """

    prompt = _validate_prompt(prompt)
    provider = _clean_text(provider).lower()

    if not 0 <= float(temperature) <= 2:
        raise ValueError("Temperature must be between 0 and 2.")

    system_prompt = (
        _clean_text(system_prompt)
        or "You are a careful and factual data analysis assistant."
    )

    if provider == "ollama":

        base_url = (
            _clean_text(base_url)
            or os.getenv("OLLAMA_BASE_URL")
            or DEFAULT_OLLAMA_URL
        ).rstrip("/")

        model = (
            _clean_text(model)
            or os.getenv("OLLAMA_MODEL")
            or DEFAULT_OLLAMA_MODEL
        )

        payload = {
            "model": model,
            "stream": False,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "options": {
                "temperature": float(temperature)
            }
        }

        data = _post_json(
            f"{base_url}/api/chat",
            payload,
            timeout=timeout
        )

        answer = (
            data.get("message", {}).get("content", "")
        )

        if not _clean_text(answer):
            raise AIProviderError(
                "Ollama returned an empty response."
            )

        return {
            "provider": "ollama",
            "model": model,
            "answer": answer.strip()
        }

    if provider == "openai":

        api_key = (
            _clean_text(api_key)
            or os.getenv("OPENAI_API_KEY", "")
        )

        if not api_key:
            raise AIProviderError(
                "OpenAI API key is missing."
            )

        base_url = (
            _clean_text(base_url)
            or os.getenv("OPENAI_BASE_URL")
            or DEFAULT_OPENAI_URL
        ).rstrip("/")

        model = (
            _clean_text(model)
            or os.getenv("OPENAI_MODEL")
            or DEFAULT_OPENAI_MODEL
        )

        payload = {
            "model": model,
            "temperature": float(temperature),
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }

        data = _post_json(
            f"{base_url}/chat/completions",
            payload,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            timeout=timeout
        )

        choices = data.get("choices", [])

        answer = (
            choices[0].get("message", {}).get("content", "")
            if choices else ""
        )

        if not _clean_text(answer):
            raise AIProviderError(
                "OpenAI returned an empty response."
            )

        return {
            "provider": "openai",
            "model": model,
            "answer": answer.strip()
        }

    raise ValueError(
        "Unsupported provider. Choose 'ollama' or 'openai'."
    )


def explain_verified_result(
    question,
    verified_result,
    provider="ollama",
    api_key=None,
    model=None,
    base_url=None
):
    """
    Ask AI to explain an already calculated result.
    The AI must not recalculate or invent missing values.
    """

    question = _validate_prompt(question)

    try:
        result_json = json.dumps(
            verified_result,
            ensure_ascii=False,
            default=str
        )
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "Verified result could not be converted to JSON."
        ) from exc

    if len(result_json) > 20000:
        raise ValueError(
            "Verified result is too large to send to AI. "
            "Send a smaller summary instead."
        )

    prompt = f"""
USER QUESTION:
{question}

VERIFIED CALCULATION RESULT:
{result_json}

INSTRUCTIONS:
1. Explain only the information present in the verified result.
2. Do not invent numbers, calculations, trends or facts.
3. If information is missing, clearly say it is unavailable.
4. Do not claim that you executed SQL or Python.
5. Give a clear, business-friendly explanation.
6. Separate observations from recommendations.
"""

    return generate_ai_response(
        prompt=prompt,
        provider=provider,
        api_key=api_key,
        model=model,
        base_url=base_url,
        system_prompt=(
            "You are a business data analyst assistant. "
            "You explain verified calculations. "
            "Never fabricate data or calculations."
        ),
        temperature=0.2
    )
