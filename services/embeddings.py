import requests

from config import (
    EMBEDDING_API_KEY,
    EMBEDDING_BASE_URL,
    EMBEDDING_MODEL
)


def get_embedding(text: str):

    payload = {
        "model": EMBEDDING_MODEL,
        "input": text
    }

    headers = {
        "Content-Type": "application/json",
        "ApiKey": EMBEDDING_API_KEY
    }

    response = requests.post(
        EMBEDDING_BASE_URL,
        json=payload,
        headers=headers,
        verify=False
    )

    response.raise_for_status()

    data = response.json()

    embedding = data["data"][0]["embedding"]

    return embedding