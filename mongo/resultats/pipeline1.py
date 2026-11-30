from pymongo import MongoClient

# Requires the PyMongo package.
# https://api.mongodb.com/python/current

client = MongoClient('mongodb+srv://said:said@cluster0.oafufg3.mongodb.net/')
result = client['fruits']['images'].aggregate([
    {
        '$group': {
            '_id': '$label', 
            'n': {
                '$sum': 1
            }, 
            'pc1_moy': {
                '$avg': {
                    '$arrayElemAt': [
                        '$features', 0
                    ]
                }
            }
        }
    }, {
        '$sort': {
            'n': -1
        }
    }
])
list(coll.aggregate(p1))