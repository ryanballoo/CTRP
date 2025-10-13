#Date started : 13/10/2025
#Author: Gamuchirai Sambaza 
#Student ID: 21698787
#Purpose: Unit Test File for the database utility unit tests: backup, export and restore

from django.test import SimpleTestCase
from database.export_utils.backup_db import backup_database 
from database.export_utils.export_logs import export_logs
from database.export_utils.restore_db import restore_database 

import os 

#ensure backup_database() creates a new backup folder or file 
class BackupUtilityTests(SimpleTestCase):
    def test_backup_creates_dir_and_file(self):
        backup_database(db_name="testdb")
        backup_path = "database/backups"
        found_zip = any(
            file.endswith(".zip") or file.endswith(".bson")
            for file in os.listdir(backup_path)
        )
        self.assertTrue(found_zip, "Backup file was not created in backup folder")


