from qdrant_client import QdrantClient
from qdrant_client.models import (
    Filter,
    FieldCondition,
    MatchValue,
)

from config import QDRANT_COLLECTION
from services.qdrant_client import client

def similarity_search(
    new_embedding,
    threshold=0.8,
    top_k=5,
    competency=None
):

    qdrant_filter = None

    if competency:

        qdrant_filter = Filter(
            must=[
                FieldCondition(
                    key="competency",
                    match=MatchValue(value=competency)
                )
            ]
        )

    response = client.query_points(
        collection_name=QDRANT_COLLECTION,
        query=new_embedding,
        limit=top_k,
        query_filter=qdrant_filter
    )

    print(response)
    
    matches = []

    for hit in response.points:

        similarity = hit.score

        if similarity >= threshold:

            matches.append(
                {
                    "similarity": round(similarity, 4),
                    "document": None,
                    "metadata": hit.payload
                }
            )


    return matches
