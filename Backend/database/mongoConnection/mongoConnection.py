#backend/database/mongo_connection.py
import sys, os 
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pymongo import MongoClient 
from django.conf import settings

from settings import MONGO_URI, MONGO_DB_NAME

#django credentials:
#MONGO_URI="mongodb+srv://cybernest82_db_user:Y9TXS9fyQgpLMQJR@ctrp.bcfvwan.mongodb.net/"
#MONGO_DB_NAME="ctrp_db"

try:
    #creating the client connection 
    client = MongoClient(MONGO_URI)

    #chooses the database and will create it if it doesn't exist
    db = client[MONGO_DB_NAME]

    #test document to forcefully create the DB
    test_collection = db["test_collection"]
    test_doc = {"message": "Hello CTRP!", "status": "successful creation"}
    test_collection.insert_one(test_doc)

    print("Successfully connected to MongoDB Atlas!")
except Exception as e:
    print("Error connecting to MongoDB Atlas:", e)
    db = None 



