from pymongo import MongoClient

# Requires the PyMongo package.
# https://api.mongodb.com/python/current

client = MongoClient('mongodb+srv://said:said@cluster0.oafufg3.mongodb.net/')
result = client['fruits']['images'].aggregate([
    {
        '$match': {
            'label': {
                '$in': [
                    'Apple Braeburn', 'Clementine'
                ]
            }
        }
    }, {
        '$addFields': {
            'norme': {
                '$sqrt': {
                    '$reduce': {
                        'input': '$features', 
                        'initialValue': 0, 
                        'in': {
                            '$add': [
                                '$$value', {
                                    '$multiply': [
                                        '$$this', '$$this'
                                    ]
                                }
                            ]
                        }
                    }
                }
            }
        }
    }, {
        '$group': {
            '_id': '$label', 
            'norme_moy': {
                '$avg': '$norme'
            }
        }
    }
])
list(coll.aggregate(p2))