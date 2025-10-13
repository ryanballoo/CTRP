import os 
import json 
import datetime 
from pymongo import MongoClient
from database.models.activity_logs.activity_logs import create_log
from .utils import ensure_dir,make_timestamp, zip_folder

def export_logs(
     uri="mongodb+srv://cybernest82_db_user:Y9TXS9fyQgpLMQJR@ctrp.bcfvwan.mongodb.net/",
     db_name="ctrp_db",
     collection_name="activity_logs",
     export_root="database/exports",
     filter_query=None
    ):

     ensure_dir(export_root)
     client = MongoClient(uri)
     db = client[db_name]
     collection = db[collection_name]
     if filter_query is None:
         filter_query = {}

     logs = list(collection.find(filter_query))
     timestamp = make_timestamp()
     export_file = os.path.join(export_root, f"logs_export_{timestamp}.json")

     with open(export_file, "w") as f:
         json.dump(logs, f, default=str, indent=4)

     zip_path = zip_folder(export_root)

     create_log(
         logID=f"SYSLOG-{timestamp}",
         userID=None,
         method="EXPORT",
         ipAddress="127.0.0.1",
         timestamp=datetime.datetime.utcnow(),
         endpoint="system/export_logs",
         description=f"Exported {len(logs)} logs to {export_file} (zipped as {zip_path})"
         )
     print(f"Logs exported successfully: {export_file}")

if __name__ == "__main__":
    export_logs()


