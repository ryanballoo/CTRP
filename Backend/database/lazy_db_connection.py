from pymongo import MongoClient

MONGO_URI = "mongodb+srv://cybernest82_db_user:Y9TXS9fyQgpLMQJR@ctrp.bcfvwan.mongodb.net/"
MONGO_DB_NAME = "ctrp_db"

_client = None
_db = None

def get_db():
    global _client, _db
    if _db is None:
        try:
            _client = MongoClient(MONGO_URI)
            _db = _client[MONGO_DB_NAME]
        except Exception as e:
            print(f"Database connection error: {e}")
            return None
    return _db