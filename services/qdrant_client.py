from qdrant_client import QdrantClient

"""
import os
from qdrant_client import QdrantClient

QDRANT_URL = os.getenv("QDRANT_URL")

if QDRANT_URL:
    client = QdrantClient(url=QDRANT_URL)
else:
    client = QdrantClient(path="./qdrant_data")
"""

client = QdrantClient(
    path="./qdrant_data"
)