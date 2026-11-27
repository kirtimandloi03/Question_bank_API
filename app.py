from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from auth import get_current_user
from services.embeddings import get_embedding
from services.profanity import check_profanity
from services.similarity import similarity_search
from services.vector_store import add_to_vector_store, modify_in_vector_store, delete_from_vector_store, id_exists, list_all_ids
from typing import Optional, Dict, List
from services.qdrant_client import client
from model import *


app = FastAPI()

# class TextPayload(BaseModel):
#     userid: str
#     qid: str
#     text: str


@app.get("/", include_in_schema=False)
def read_root():
    return {"message": "Hello from FastAPI!"}

#temporary to check login in streamlit
@app.get("/login-check", include_in_schema=True)
def login_check(user=Depends(get_current_user)):
    return {"status": "ok"}

@app.post("/check_question", include_in_schema=True)
def check_question(
    payload: QuestionPayload,
    user=Depends(get_current_user)
):

    if id_exists(payload.userID, payload.QID):
        raise HTTPException(
            status_code=400,
            detail="QID already exists"
        )

    profanity_result = check_profanity(
        payload.QText
    )

    embedding = get_embedding(
        payload.QText.question
    )

    matches = similarity_search(
        embedding,
        threshold=payload.threshold,
        competency=payload.competency
    )

    similar = [
        {
            "QID": str(match["metadata"]["QID"]),
            "similarity": float(match["similarity"])
        }
        for match in matches
    ]

    return {
        "profanity": profanity_result["CLASSIFICATION"],
        "profane_details": profanity_result["REASON"],
        "similar": similar
    }

@app.post("/add")
def add_question(payload: QuestionPayload):

    # Duplicate QID Check
    if id_exists(payload.userID, payload.QID):
        raise HTTPException(
            status_code=400,
            detail="QID already exists"
        )


    # Embedding from question only
    embedding = get_embedding(
        payload.QText.question
    )

    # Save in Qdrant
    add_to_vector_store(
        payload.userID,
        payload.QID,
        payload.competency,
        payload.SBU,
        embedding
    )

    return {
        "status": "added"
    }

