import logging
import os
import sys

LOG_DIR_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs")
LOG_PATH = os.path.join(LOG_DIR_PATH, "archon.log")

# Ensure logs folder exists
os.makedirs(LOG_DIR_PATH, exist_ok=True)

# Standardize the log format
log_format = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

# File Handler
file_handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
file_handler.setFormatter(log_format)

# Console Handler
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(log_format)

# Configure Root Logger
root_logger = logging.getLogger()
root_logger.setLevel(logging.INFO)

# Clear existing handlers just in case to prevent duplicate logs
if root_logger.hasHandlers():
    root_logger.handlers.clear()

root_logger.addHandler(file_handler)
root_logger.addHandler(console_handler)

def log_info(message):
    logging.info(message)

def log_error(message):
    logging.error(message)