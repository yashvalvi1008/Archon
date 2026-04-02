"""
Compression Module — Handles zipping files to save space before encryption.
"""
import gzip
import shutil
import logging

logger = logging.getLogger(__name__)


def compress_file(source_path: str, dest_path: str) -> str:
    """
    Compresses a file using gzip.
    Returns the path to the compressed file.
    """
    # Append .gz if it isn't already there
    if not dest_path.endswith(".gz"):
        dest_path += ".gz"

    try:
        with open(source_path, "rb") as f_in:
            with gzip.open(dest_path, "wb") as f_out:
                shutil.copyfileobj(f_in, f_out)
        
        return dest_path
    
    except Exception as e:
        logger.error(f"[COMPRESSION FAIL] Could not compress {source_path}: {e}")
        raise


def decompress_file(source_path: str, dest_path: str) -> str:
    """
    Decompresses a gzip file perfectly back to its original state.
    Returns the path to the decompressed file.
    """
    try:
        with gzip.open(source_path, "rb") as f_in:
            with open(dest_path, "wb") as f_out:
                shutil.copyfileobj(f_in, f_out)
                
        return dest_path
        
    except Exception as e:
        logger.error(f"[DECOMPRESSION FAIL] Could not decompress {source_path}: {e}")
        raise
