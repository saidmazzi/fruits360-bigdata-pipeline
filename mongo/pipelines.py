"""Pipelines d'agrégation MongoDB exécutés en Python (pymongo).
Les mêmes pipelines sont exécutés dans Compass (voir pipelines.json et screenshots/)."""
import json, os
from pathlib import Path
from pymongo import MongoClient

coll = MongoClient(os.environ["MONGO_URI"])["fruits"]["images"]
pipelines = json.loads(Path(__file__).with_name("pipelines.json").read_text(encoding="utf-8"))

for name, pipeline in pipelines.items():
    res = list(coll.aggregate(pipeline))
    print(f"\n=== {name} : {len(res)} résultats ===")
    for doc in res[:5]:
        print(doc)
