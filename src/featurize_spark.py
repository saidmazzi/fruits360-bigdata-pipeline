"""Features MobileNetV2 distribuées avec PySpark (broadcast + pandas UDF), puis PCA."""
import io
from typing import Iterator
import numpy as np, pandas as pd
from PIL import Image
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, element_at, split, pandas_udf
from pyspark.ml.functions import array_to_vector, vector_to_array
from pyspark.ml.feature import PCA
from tensorflow.keras import Model
from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2, preprocess_input

PATH_DATA = "/content/data/sample"
PATH_OUT = "/content/out/features"
K_PCA = 50

spark = (SparkSession.builder.appName("fruits_features").master("local[2]")
         .config("spark.driver.memory", "6g")
         .config("spark.sql.execution.arrow.maxRecordsPerBatch", "64")
         .getOrCreate())
sc = spark.sparkContext

images = (spark.read.format("binaryFile")
          .option("pathGlobFilter", "*.jpg").option("recursiveFileLookup", "true")
          .load(PATH_DATA)
          .withColumn("label", element_at(split(col("path"), "/"), -2)))

base = MobileNetV2(weights="imagenet", include_top=True, input_shape=(224, 224, 3))
bc_weights = sc.broadcast(Model(base.input, base.layers[-2].output).get_weights())

def model_fn():
    m = MobileNetV2(weights=None, include_top=True, input_shape=(224, 224, 3))
    m = Model(m.input, m.layers[-2].output)
    m.set_weights(bc_weights.value)
    return m

def preprocess(content: bytes):
    img = Image.open(io.BytesIO(content)).convert("RGB").resize((224, 224))
    return preprocess_input(np.asarray(img, dtype="float32"))

@pandas_udf("array<float>")
def featurize_udf(batches: Iterator[pd.Series]) -> Iterator[pd.Series]:
    model = model_fn()  # chargé une fois par worker
    for s in batches:
        preds = model.predict(np.stack(s.map(preprocess)), verbose=0)
        yield pd.Series([p.astype("float32").tolist() for p in preds])

features = images.repartition(8).select("path", "label", featurize_udf("content").alias("features"))
features.write.mode("overwrite").parquet(PATH_OUT)

sdf = spark.read.parquet(PATH_OUT).withColumn("vec", array_to_vector("features"))
pca = PCA(k=K_PCA, inputCol="vec", outputCol="pca").fit(sdf)
print("Variance expliquée :", round(float(sum(pca.explainedVariance)), 3))
reduced = (pca.transform(sdf).withColumn("pca_arr", vector_to_array("pca"))
           .select("path", "label", "pca_arr"))
reduced.write.mode("overwrite").parquet(PATH_OUT + "_pca50")
