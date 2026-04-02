import sys
import os
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.db.session import SessionLocal, engine, Base
from app.db.repositories.chain_repo import append_to_chain
from app.core.verification.chain_validator import validate_chain
from app.core.verification.hash_generator import generate_hash

def setup_env():
    # Make sure we have a fresh DB table for HashChain and a backups folder
    Base.metadata.create_all(bind=engine)
    os.makedirs("backups", exist_ok=True)
    db = SessionLocal()
    # For demo purposes, clear the existing chain to show a fresh run
    # (Dangerous in prod, but fine for demo!)
    from app.db.models.hash_chain import HashChain
    db.query(HashChain).delete()
    db.commit()
    return db

def create_mock_backup(file_name, content):
    file_path = os.path.join("backups", file_name)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    return file_path

def main():
    print("\n--- PHASE 1: Building the Blockchain ---")
    db = setup_env()
    
    backups_created = []

    # Simulate 3 daily backups
    for i in range(1, 4):
        print(f"[*] Running Backup #{i}...")
        file_path = create_mock_backup(f"backup_day_{i}.txt", f"Data for day {i}\\nAll systems secure.")
        file_hash = generate_hash(file_path)
        
        # Append to blockchain
        chain_record = append_to_chain(db, file_path, file_hash)
        print(f"    -> Sealed block #{chain_record.id}. Chain Hash: {chain_record.hash_value[:16]}...")
        backups_created.append(file_path)
        time.sleep(1)
        
    print("\n--- PHASE 2: Validating the Blockchain ---")
    print("[*] Running Cryptographic Validator on Ledger...")
    result = validate_chain(db)
    if result["is_valid"]:
        print(f"✅ SUCCESS: {result['message']}")
    else:
        print(f"❌ FAIL: {result['message']}")
        
    print("\n--- PHASE 3: Simulating Ransomware Tampering ---")
    # Tampering with Backup #2
    target_file = backups_created[1]
    print(f"⚠️  Maliciously changing the contents of {target_file} without the system knowing...")
    
    with open(target_file, "a", encoding="utf-8") as f:
        f.write("\\n[RANSOMWARE ENCRYPTED]")
        
    print("\n--- PHASE 4: Validating the Defenses ---")
    print("[*] Running Cryptographic Validator on Ledger again...")
    time.sleep(1)
    
    result = validate_chain(db)
    if result["is_valid"]:
        print(f"✅ SUCCESS: {result['message']}")
    else:
        print(f"🚨 CRITICAL ALERT DETECTED 🚨")
        print(f"❌ {result['message']}")

    print("\n[✓] Demo complete. The system is cryptographically secure.")
    db.close()

if __name__ == "__main__":
    main()
