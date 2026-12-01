import json
import requests

from model import QText

from config import (
    LLM_API_KEY,
    LLM_BASE_URL,
    LLM_MODEL
)


def check_profanity(payload: QText):

    try:

        json_qtext = json.dumps(
            payload.model_dump()
        )

        prompt = f"""You are an expert auditor specializing in identifying inappropriate language or content in multiple-choice questions (MCQs). 
        Your task is to analyze the provided MCQ text (formatted as JSON) and determine if it contains any of the following:

        - Vulgar, obscene, or abusive language (including slang, profanity, and masked profanity, such as partial censorship like f***ing, a**hole, b*tch, etc.)
        - Violent content, threats, or references to harm
        - Racial discrimination, harmful stereotypes, or derogatory remarks about any group
        - Hate speech or incitement to violence or harm

        Important:
        - Pay close attention to common masking techniques used to hide profanity (e.g., replacing letters with symbols like *, #, !, @, or partial asterisks).
        - If any masked or explicit profanity or inappropriate content is found in the question or any option, classify the entire MCQ as 'CENSOR'.
         Output format:
        - Classification: 'CENSOR' or 'NEUTRAL'
        - Reason: Explain why the MCQ was classified this way, citing specific words or content found (or lack thereof).

Output JSON only:

{{
    "CLASSIFICATION": "CENSOR or NEUTRAL",
    "REASON": "explanation"
}}

MCQ:
{json_qtext}
"""

        headers = {
            "accept": "*/*",
            "ApiKey": LLM_API_KEY,
            "Content-Type": "application/json"
        }

        request_payload = {
            "model": LLM_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }

        response = requests.post(
            LLM_BASE_URL,
            headers=headers,
            json=request_payload,
            verify=False
        )

        print("STATUS:", response.status_code)
        print("BODY:", response.text)

        response.raise_for_status()

        data = response.json()

        content = data["choices"][0]["message"]["content"]

        response_data = json.loads(content)

        classification = response_data.get(
            "CLASSIFICATION",
            "NEUTRAL"
        )

        reason = response_data.get(
            "REASON",
            ""
        )

        profanity = (
            classification.upper() == "CENSOR"
        )

        return {
            "CLASSIFICATION": profanity,
            "REASON": reason
        }

    except Exception as e:

        print("Error:", e)

        return {
            "CLASSIFICATION": False,
            "REASON": str(e)
        }