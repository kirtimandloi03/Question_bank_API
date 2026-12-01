from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    PointIdsList
)

from config import QDRANT_COLLECTION
from services.qdrant_client import client

"""
client = QdrantClient(
    url=os.getenv("QDRANT_URL")
)
"""

EMBEDDING_DIMENSION = 1024


def create_collection():
    collections = [
        c.name
        for c in client.get_collections().collections
    ]

    if QDRANT_COLLECTION not in collections:

        client.create_collection(
            collection_name=QDRANT_COLLECTION,
            vectors_config=VectorParams(
                size=EMBEDDING_DIMENSION,
                distance=Distance.COSINE
            )
        )

        print(f"Collection '{QDRANT_COLLECTION}' created")

    else:
        print(f"Collection '{QDRANT_COLLECTION}' already exists")


# Create collection on startup
create_collection()


def get_point_id(userID, QID):
    """
    Generate deterministic point id.
    Same userID + QID always gets same id.
    """
    return abs(hash(f"{userID}:{QID}")) % (10**12)


def add_to_vector_store(userID, QID, competency, SBU, embedding):
    try:

        metadata = {
            "userID": userID,
            "QID": QID,
            "competency": competency,
            "SBU": SBU
        }

        point_id = get_point_id(userID, QID)

        client.upsert(
            collection_name=QDRANT_COLLECTION,
            points=[
                PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload=metadata
                )
            ]
        )

    except Exception as e:
        print(f"Failed to add to vector store: {e}")


def modify_in_vector_store(userID, QID, competency, SBU, embedding):

    delete_from_vector_store(userID, QID)

    add_to_vector_store(
        userID,
        QID,
        competency,
        SBU,
        embedding
    )


def delete_from_vector_store(userID, QID):

    point_id = get_point_id(userID, QID)

    client.delete(
        collection_name=QDRANT_COLLECTION,
        points_selector=PointIdsList(
            points=[point_id]
        )
    )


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


def id_exists(userID, QID):

    point_id = get_point_id(userID, QID)

    result = client.retrieve(
        collection_name=QDRANT_COLLECTION,
        ids=[point_id]
    )

    return len(result) > 0


def list_all_ids():

    points, _ = client.scroll(
        collection_name=QDRANT_COLLECTION,
        limit=10000,
        with_payload=True,
        with_vectors=False
    )

    ids = []

    for point in points:

        qid = point.payload.get("QID")

        if qid:
            ids.append(qid)

    return ids


def close_client():
    client.close()