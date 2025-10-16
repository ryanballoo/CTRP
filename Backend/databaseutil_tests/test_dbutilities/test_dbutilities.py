#Date started : 13/10/2025
#Author: Gamuchirai Sambaza 
#Student ID: 21698787
#Purpose: Unit Test File for the database utility unit tests: backup, export and restore

from django.test import SimpleTestCase
from database.export_utils.backup_db.backup_db import backup_database 
from database.export_utils.export_db.export_db import export_database
from database.export_utils.restore_db.restore_db import restore_database 

import os 

#ensure backup_database() creates a new backup folder or file 
class BackupUtilityTests(SimpleTestCase):
    def test_backup_creates_dir_and_file(self):
        backup_database(db_name="ctrp_db")
        backup_path = "database/backups"
        found_zip = any(
            file.endswith(".zip") or file.endswith(".bson")
            for root, dirs, files in os.walk(backup_path)
            for file in files
        )
        self.assertTrue(found_zip, "Backup file was not created in backup folder")

#ensure export_database() produces a JSON or CSV export files 
class ExportUtilityTests(SimpleTestCase):
    def test_export_creates_json_or_csv(self):
        export_database(db_name="ctrp_db", export_format="json")
        export_dir = "database/exports"
        found_export = any(
            file.endswith(".json") for root, dirs, files in os.walk(export_dir) for file in files)
        self.assertTrue(found_export, "No JSON export file was created")

#ensure the database is restored successfully
class RestoreUtilityTests(SimpleTestCase):
        def test_restore_runs_without_error(self):
            try:
                restore_database("database/backups/backup_20251016_134617/ctrp_db", db_name="ctrp_db")
                success = True
            except Exception as e:
                print("Restore failed:", e)
                success = False
            self.assertTrue(success, "Restore utility raised as an exception")