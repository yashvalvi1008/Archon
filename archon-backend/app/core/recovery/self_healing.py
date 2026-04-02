import os
import shutil
from sqlalchemy.orm import Session
from app.db.repositories.node_repo import get_all_nodes
from app.core.storage.node_manager import check_node_health

def heal_cluster(db: Session, filename: str):
    """
    Scans all reachable nodes for the file. 
    If a node is missing it, replicates it from a sibling node that has it.
    """
    nodes = get_all_nodes(db)
    
    healthy_paths = []
    missing_nodes = []
    
    for node in nodes:
        # Only check nodes whose disk is physically reachable
        if check_node_health(db, node):
            file_path = os.path.join(node.base_path, filename)
            if os.path.exists(file_path):
                healthy_paths.append(file_path)
            else:
                missing_nodes.append(node)
    
    if not healthy_paths:
        print(f"🚨 FATAL: File {filename} is missing from ALL nodes. Unrecoverable data loss.")
        return
        
    source_file = healthy_paths[0]
    
    # Heal the nodes missing the file
    for node in missing_nodes:
        dest_path = os.path.join(node.base_path, filename)
        print(f"⚕️  SELF-HEALING INITIATED: Reconstructing missing '{filename}' on {node.name}...")
        shutil.copy2(source_file, dest_path)
        print(f"    -> Successfully rebuilt replica at {dest_path}")
