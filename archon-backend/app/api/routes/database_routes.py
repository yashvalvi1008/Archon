from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
import pymysql

from app.db.session import SessionLocal
from app.core.security.auth import get_current_user
from app.db.models.user import User

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class DBConnectionRequest(BaseModel):
    host: str
    port: str
    dbName: str
    username: str
    password: str

@router.post("/test", summary="Test Remote Database Connection")
def test_connection(config: DBConnectionRequest, user=Depends(get_current_user)):
    """
    Attempts to connect to the provided external database credentials using pymysql.
    """
    try:
        port_int = int(config.port)
        conn = pymysql.connect(
            host=config.host,
            user=config.username,
            password=config.password,
            database=config.dbName,
            port=port_int,
            connect_timeout=5
        )
        version_query = "SELECT VERSION();"
        with conn.cursor() as cursor:
            cursor.execute(version_query)
            version = cursor.fetchone()[0]
        
        conn.close()
        return {"success": True, "message": f"Connection successful! Version: {version}", "version": version}
    
    except pymysql.MySQLError as e:
        # e.args typically is (error_code, msg)
        msg = e.args[1] if len(e.args) > 1 else str(e)
        return {"success": False, "message": f"Connection failed: {msg}"}
    except ValueError:
        return {"success": False, "message": "Connection failed: Invalid port number format."}
    except Exception as e:
        return {"success": False, "message": f"Connection failed: {str(e)}"}

@router.post("/save", summary="Save Database Connection Credentials")
def save_connection(config: DBConnectionRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """
    Persists the connection credentials to the authenticated user's record.
    """
    try:
        user.db_host = config.host
        user.db_port = int(config.port)
        user.database_name = config.dbName
        user.db_user = config.username
        user.db_password = config.password
        user.connected = True
        
        db.commit()
        return {"success": True, "message": "Connection configuration saved."}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
