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

"""
@app.post("/modify", include_in_schema=False)
def modify_text(payload: QuestionPayload, user=Depends(get_current_user)):
    # 1.1. Profanity check on question
    if check_profanity(payload.question):
        raise HTTPException(status_code=400, detail="Your question contains language that is not appropriate for this platform. Please revise the wording to remove any offensive, disrespectful, or inappropriate terms.")

    # 1.2. Profanity check on options (if present)
    if payload.options:
        for key, option_text in payload.options.items():
            if check_profanity(option_text):
                raise HTTPException(status_code=400, detail=f"Option {key} contains language that is not appropriate for this platform. Please revise the wording to remove any offensive, disrespectful, or inappropriate terms.")
    # 2. Similarity Check
    embedding = get_embedding(payload.question)
    similar = similarity_search(embedding)
    if similar:
        return {
            "warning": "Similar entries found. Not added.",
            "matches": similar
        }

    # 3. Perform modification
    modify_in_vector_store(payload.userid, payload.qid, payload.question, embedding)
    return {"status": "modified",
            "similar_matches": similar}


@app.post("/delete", include_in_schema=False)
def delete_text(payload: DeletePayload, user=Depends(get_current_user)):

    delete_from_vector_store(payload.userid, payload.qid)
    return {"status": "deleted"}


@app.get("/list-all", include_in_schema=False)
def list_all_documents(user=Depends(get_current_user)):
    ids = list_all_ids()
    return {"ids": ids}

#temporary to check login in streamlit
@app.get("/login-check", include_in_schema=False)
def login_check(user=Depends(get_current_user)):
    return {"status": "ok"}


@app.post("/bulk-insert", include_in_schema=False)
def bulk_insert(payload: BulkInsertRequest, user=Depends(get_current_user)):
    inserted = []
    skipped = []

    for item in payload.questions:
        qid = item.qid
        question = item.question
        options = item.options or {}

        if id_exists(payload.userid, qid):
            skipped.append({"qid": qid, "reason": "Duplicate QID"})
            continue

        if check_profanity(question):
            skipped.append({"qid": qid, "reason": "Profanity in question"})
            continue

        for key, val in options.items():
            if check_profanity(val):
                skipped.append({"qid": qid, "reason": f"Profanity in option {key}"})
                break
        else:
            embedding = get_embedding(question)
            add_to_vector_store(payload.userid, qid, question, embedding)
            inserted.append(qid)

    return {
        "inserted_count": len(inserted),
        "skipped_count": len(skipped),
        "inserted": inserted,
        "skipped": skipped
    }
"""