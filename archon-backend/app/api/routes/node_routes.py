from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.core.recovery.self_healing import heal_cluster
from app.core.storage.distributor import retrieve_file

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/heal", summary="Trigger Cluster Self-Healing")
def trigger_healing(filename: str, db: Session = Depends(get_db)):
    """
    Scans the targeted storage cluster for missing nodes and reconstructs the data.
    """
    try:
        heal_cluster(db, filename)
        return {"status": "success", "message": f"Cluster healing routing completed for {filename}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/retrieve", summary="Retrieve a Backup (Failover routing)")
def fetch_backup(filename: str, db: Session = Depends(get_db)):
    """
    Transparently locates the fastest healthy node holding the requested replica.
    """
    path = retrieve_file(db, filename)
    if not path:
        raise HTTPException(status_code=404, detail="File not found on any healthy node")
    return {"status": "success", "retrieved_from": path}
