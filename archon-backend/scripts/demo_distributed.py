import sys
import os
import shutil
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.db.session import SessionLocal, engine, Base
from app.db.repositories.node_repo import setup_default_nodes, get_all_nodes
from app.core.storage.node_manager import check_node_health
from app.core.storage.distributor import replicate_file, retrieve_file
from app.core.recovery.self_healing import heal_cluster

def setup_env():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    # Clean slate for the DB portion of nodes to prevent Unique Constraint errors if re-run
    from app.db.models.storage_node import StorageNode
    db.query(StorageNode).delete()
    db.commit()
    
    # Initialize the 3 nodes in DB
    setup_default_nodes(db)
    
    # Ensure physical folders exist
    nodes = get_all_nodes(db)
    for node in nodes:
        os.makedirs(node.base_path, exist_ok=True)
        
    return db

def create_mock_backup(file_name, content):
    os.makedirs("backups", exist_ok=True)
    file_path = os.path.join("backups", file_name)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    return file_path

def main():
    print("\n--- PHASE 1: Bootstrapping Distributed Cluster ---")
    db = setup_env()
    print("[*] Storage Nodes initialized and globally registered.")
    
    print("\n--- PHASE 2: Replicating a New Backup ---")
    file_path = create_mock_backup("mission_critical_db.sql", "INSERT INTO users VALUES ('admin');")
    print(f"[*] Generated new backup: {file_path}")
    
    replicated_paths = replicate_file(db, file_path)
    for p in replicated_paths:
        print(f"    -> Replicated to: {p}")
        
    print("\n--- PHASE 3: Simulating a Datacenter Disaster ---")
    nodes = get_all_nodes(db)
    target_node = nodes[1]  # The second node
    print(f"⚠️  DISASTER: Terminating '{target_node.name}' and formatting its drive...")
    shutil.rmtree(target_node.base_path, ignore_errors=True)
    time.sleep(1)
    
    # Check health just to trigger the CRITICAL offline log
    check_node_health(db, target_node)
    
    print("\n--- PHASE 4: Failover Retrieval ---")
    print("[*] Simulating a user requesting a restore of 'mission_critical_db.sql'...")
    retrieved = retrieve_file(db, "mission_critical_db.sql")
    if retrieved:
        print(f"✅ SUCCESS: System transparently failed over to {retrieved} without data loss.")
    else:
        print("❌ FAIL: Could not retrieve the file!")
        
    print("\n--- PHASE 5: Triggering Self-Healing Cluster Daemon ---")
    print("[*] The dead node's hardware has been replaced. Bringing it back online (empty disk)...")
    os.makedirs(target_node.base_path, exist_ok=True) # Hardware replaced, disk is empty
    time.sleep(1)
    
    # Check health to trigger RECOVERY online log
    check_node_health(db, target_node)
    
    print("[*] Running Self-Healing routine on 'mission_critical_db.sql'...")
    heal_cluster(db, "mission_critical_db.sql")
    
    print("\n[✓] Demo complete. The system is fully fault-tolerant and self-healing.")
    db.close()

if __name__ == "__main__":
    main()
