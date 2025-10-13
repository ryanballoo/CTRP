<<<<<<< HEAD
import os 
import json 
import csv

from datetime import datetime
from pymongo import MongoClient 

#small JSON converter function 
def json_converter(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not seralizable")

#export mongodb collections to JSON or CSV files
def export_database(db_name="ctrp_db", export_format="json"):
    client = MongoClient("mongodb+srv://cybernest82_db_user:Y9TXS9fyQgpLMQJR@ctrp.bcfvwan.mongodb.net/")
    db = client[db_name]

    #create export directory
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    export_dir = os.path.join("database", "exports", f"{db_name}_{timestamp}")
    os.makedirs(export_dir, exist_ok=True)

    #loop through each collection in DB
    for collection_name in db.list_collection_names():
        collection = db[collection_name]
        data = list(collection.find())

        if not data:
            continue  #skips empty collections

        file_path = os.path.join(export_dir, f"{collection_name}.{export_format}")

        #export to JSON
        if export_format.lower() == "json":
            for d in data:
                d["_id"] = str(d["_id"]) #convert object ID to string 
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, default=json_converter)
            print(f"Exported {collection_name} to {file_path}")

        #export to CSV
        elif export_format.lower() == "csv":
            keys = set().union(*(doc.keys() for doc in data))
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(data)
            print(f"Exported {collection_name} to {file_path}")

        else:
            raise ValueError("Invalid export  format. Choose 'json' or 'csv'. ")

    client.close()
    print("Database export completed successfully!: Files saved in: {export_dir}")
=======
>>>>>>> b6d451a (fix(databaseutil_tests): removed test_dbutilities and export_logs.py due to accidental deletion of the .py file and proj. file in order to recreate it)

