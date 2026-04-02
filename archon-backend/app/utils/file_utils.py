import os
from datetime import datetime

BASE_DIR = "storage/node1"

def generate_backup_path(db_name):
    os.makedirs(BASE_DIR, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    return os.path.join(BASE_DIR, f"{db_name}_{timestamp}.sql")