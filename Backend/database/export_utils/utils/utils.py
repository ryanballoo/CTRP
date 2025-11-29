#Date started: 06/10/2025
#Author: Gamuchirai Sambaza 
#Purpose: This is the utilities helper script to assist in database backup, rxport or restore.

import os 
import shutil 
import datetime 

def make_timestamp():
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)
    return path

def zip_folder(folder_path):
    timestamp = make_timestamp()
    zip_path = shutil.make_archive(f"{folder_path}_{timestamp}", 'zip', folder_path)
    print(f"Folder zipped: {zip_path}")
    return zip_path


