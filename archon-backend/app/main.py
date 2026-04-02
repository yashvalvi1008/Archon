import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.session import SessionLocal, engine, Base
from app.db.repositories.node_repo import setup_default_nodes
from app.db.repositories.user_repo import get_user_by_email, create_user
from app.core.security.auth import hash_password

from app.api.routes import backup_routes, restore_routes, verify_routes, scheduler_routes, node_routes, auth_routes, users_routes, logs_routes, database_routes
from app.db import base as _db_base  # noqa: F401  (register models)

# Ensure DB and default nodes are set up (models registered via app.db.base import)
Base.metadata.create_all(bind=engine)
with SessionLocal() as db:
    setup_default_nodes(db)
    # Seed demo accounts so the frontend works immediately.
    # (Frontend shows these demo credentials on the login page.)
    admin_email = "admin@archon.io"
    user_email = "user@archon.io"
    admin = get_user_by_email(db, admin_email)
    if not admin:
        create_user(
            db,
            name="Demo Admin",
            username="admin",
            email=admin_email,
            password_hash=hash_password("demo"),
            role="admin",
        )
    u = get_user_by_email(db, user_email)
    if not u:
        create_user(
            db,
            name="Demo User",
            username="user",
            email=user_email,
            password_hash=hash_password("demo"),
            role="user",
        )

app = FastAPI(
    title="Secure Automated Backup System",
    description="Enterprise backup system with Blockchain Audit Trail and Distributed Storage",
    version="1.0.0"
)

_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,"
    "http://localhost:5174,http://127.0.0.1:5174,"
    "http://localhost:3000,http://127.0.0.1:3000"
).split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in _origins if o.strip()],
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(backup_routes.router, prefix="/api/v1/backups", tags=["Backup"])
app.include_router(restore_routes.router, prefix="/api/v1/restore", tags=["Restore"])
app.include_router(verify_routes.router, prefix="/api/v1/verify", tags=["Security & Audit"])
app.include_router(scheduler_routes.router, prefix="/api/v1/scheduler", tags=["Scheduler Engine"])
app.include_router(node_routes.router, prefix="/api/v1/nodes", tags=["Distributed Storage"])
app.include_router(auth_routes.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(users_routes.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(logs_routes.router, prefix="/api/v1/logs", tags=["Logs"])
app.include_router(database_routes.router, prefix="/api/v1/database", tags=["Database"])

if __name__ == "__main__":
    import uvicorn
    print("\n🚀 Starting Enterprise Backup Server...\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)