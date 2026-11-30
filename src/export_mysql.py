"""Génère import_data.sql (INSERT par lots) à partir des collections MongoDB."""
import os
import pandas as pd
from pymongo import MongoClient

db = MongoClient(os.environ["MONGO_URI"])["fruits"]
cl = pd.DataFrame(list(db["classes"].find({}, {"_id": 0, "label": 1, "famille": 1, "calories_100g": 1})))
im = pd.DataFrame(list(db["images"].find({}, {"_id": 0, "path": 1, "label": 1, "cluster": 1})))

def q(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return "NULL"
    if isinstance(v, (int, float)):
        return str(int(v)) if float(v).is_integer() else str(v)
    return "'" + str(v).replace("\\", "\\\\").replace("'", "\\'") + "'"

def inserts(table, cols, rows, batch=500):
    out = []
    for i in range(0, len(rows), batch):
        vals = ",\n".join("(" + ", ".join(q(v) for v in r) + ")" for r in rows[i:i + batch])
        out.append(f"INSERT INTO {table} ({', '.join(cols)}) VALUES\n{vals};\n")
    return "\n".join(out)

with open("import_data.sql", "w", encoding="utf-8") as f:
    f.write("USE fruits;\nSET FOREIGN_KEY_CHECKS=0;\nDELETE FROM images_cluster;\nDELETE FROM classes;\n")
    f.write(inserts("classes", ["label", "famille", "calories_100g"], cl[["label", "famille", "calories_100g"]].values.tolist()))
    f.write(inserts("images_cluster", ["path", "label", "cluster"], im[["path", "label", "cluster"]].values.tolist()))
    f.write("SET FOREIGN_KEY_CHECKS=1;\n")
print("import_data.sql généré")
