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
            }
        }
    }, {
        '$lookup': {
            'from': 'classes', 
            'localField': '_id', 
            'foreignField': 'label', 
            'as': 'info'
        }
    }, {
        '$unwind': '$info'
    }, {
        '$project': {
            '_id': 0, 
            'label': '$_id', 
            'n': 1, 
            'famille': '$info.famille', 
            'calories': '$info.calories_100g'
        }
    }
])
list(coll.aggregate(p3))