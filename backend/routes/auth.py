from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import Admin
from backend.schemas import LoginRequest, Token

router = APIRouter(prefix="/api/auth", tags=["Auth"])

@router.post("/login", response_model=Token)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Recruiter / Admin Login endpoint.
    Default credentials: admin / admin123
    """
    username = (request.username or "").strip()
    password = (request.password or "").strip()

    admin = db.query(Admin).filter(Admin.username == username).first()
    
    # Auto-create admin if it doesn't exist
    if not admin:
        if username == "admin" and password == "admin123":
            admin = Admin(username="admin", password_hash="admin123")
            db.add(admin)
            db.commit()
            db.refresh(admin)
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )
    
    # Verify password & auto-heal default admin
    if admin.password_hash != password:
        if username == "admin" and password == "admin123":
            admin.password_hash = "admin123"
            db.commit()
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )

    return {
        "access_token": f"bearer-token-{admin.username}",
        "token_type": "bearer",
        "username": admin.username
    }
