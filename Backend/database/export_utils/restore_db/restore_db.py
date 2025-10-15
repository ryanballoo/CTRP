#Date Started: 06/10/2025
#Author: Gamuchirai Sambaza 
#Student ID: 21698787
#Purpose: script to restore the database from backup 

import subprocess 
import datetime
import os
from database.models.activity_logs.activity_logs import create_log

def restore_database(backup_path, db_name="ctrp_db", uri="mongodb+srv://cybernest82_db_user:Y9TXS9fyQgpLMQJR@ctrp.bcfvwan.mongodb.net/"):
    if not os.path.exists(backup_path):
        print(f"Backup path not found: {backup_path}")
        return
    
    timestamp = datetime.datetime.utcnow()
    command = [
        "mongorestore",
        f"--uri={uri}/{db_name}",
        backup_path
        ]

    try: 
        subprocess.run(command, check=True)
        create_log(
            logID=f"SYSLOG-{timestamp.timestamp()}",
            userID=None,
            method="RESTORE",
            ipAddress="127.0.0.1",
            timestamp=timestamp,
            endpoint="system/restore",
            description=f"Database restored from {backup_path}"
            )
        print(f"Restore completed successfully.")

    except subprocess.CalledProcessError as e:
        create_log(
            logID=f"SYSLOG-{timestamp.timestamp()}",
            userID=None,
            method="RESTORE_ERROR",
            ipAddress="127.0.0.1",
            timestamp=timestamp,
            endpoint="system/restore",
            description=f"Restore failed: str{(e)}"
            )
        print(f"Restore failed: {e}")

if __name__ == "__main__":
    restore_database("database/backups/backup_20251004_120000")

