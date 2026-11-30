"""Ingestion des features réduites dans MongoDB Atlas."""
import os
import pandas as pd
from pymongo import MongoClient, ASCENDING

uri = os.environ["MONGO_URI"]  # ou google.colab.userdata.get("MONGO_URI")
pdf = pd.read_parquet("/content/out/features_pca50")

client = MongoClient(uri)
coll = client["fruits"]["images"]
coll.drop()
docs = [{"path": r.path, "label": r.label, "features": [float(x) for x in r.pca_arr]}
        for r in pdf.itertuples()]
for i in range(0, len(docs), 1000):
    coll.insert_many(docs[i:i + 1000], ordered=False)
coll.create_index([("label", ASCENDING)])
coll.create_index("path", unique=True)
print("Documents :", coll.count_documents({}))
