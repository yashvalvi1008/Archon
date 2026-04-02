import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__) + "/../../")

BACKUP_DIR = os.path.join(BASE_DIR, "storage/node1")

# Ensure backup directory exists
os.makedirs(BACKUP_DIR, exist_ok=True)