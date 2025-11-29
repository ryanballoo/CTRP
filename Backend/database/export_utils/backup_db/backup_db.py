import os 
import sys
import datetime 
import subprocess

from database.models.activity_logs.activity_logs import create_log
from database.export_utils.utils.utils import ensure_dir, make_timestamp, zip_folder

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

def backup_database(db_name="ctrp_db", uri="mongodb+srv://cybernest82_db_user:Y9TXS9fyQgpLMQJR@ctrp.bcfvwan.mongodb.net/", backup_root="database/backups"):
    timestamp = make_timestamp()
    backup_path = ensure_dir(os.path.join(backup_root, f"backup_{timestamp}"))

    clean_uri = uri.rstrip("/")
    command = [
        "mongodump",
        f"--uri={clean_uri}/{db_name}",
        f"--out={backup_path}"
        ]

    try:
        subprocess.run(command, check=True)
        zip_path = zip_folder(backup_path)

        create_log(
            logID=f"SYSLOG-{timestamp}",
            userID=None,
            method="BACKUP",
            ipAddress="127.0.0.1",
            timestamp=datetime.datetime.utcnow(),
            endpoint="system/backup"
            )

        print(f"Backup completed and logged: {zip_path}")

    except subprocess.CalledProcessError as e:
        create_log(
            logID=f"SYSLOG-{timestamp}",
            userID=None,
            method="BACKUP_ERROR",
            ipAddress="127.0.0.1",
            timestamp=datetime.datetime.utcnow(),
            endpoint="system/backup"
            )

        print(f"Backup failed: {e}")

if __name__ == "__main__":
    backup_database()
