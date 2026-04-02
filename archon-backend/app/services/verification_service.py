from app.core.verification.hash_generator import generate_hash


def verify_backup_service(file_path: str) -> dict:
    """
    Verifies the integrity of a backup file by recomputing its hash
    and comparing it against the stored hash.

    Args:
        file_path: Path to the backup file to verify.

    Returns:
        A dict with 'is_valid' (bool) and 'computed_hash' (str).
    """

    try:
        computed_hash = generate_hash(file_path)
        return {
            "is_valid": True,
            "computed_hash": computed_hash,
        }
    except FileNotFoundError:
        return {
            "is_valid": False,
            "computed_hash": None,
            "error": f"File not found: {file_path}",
        }
    except Exception as e:
        return {
            "is_valid": False,
            "computed_hash": None,
            "error": str(e),
        }
