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
    admin = db.query(Admin).filter(Admin.username == request.username).first()
    
    # Auto-seed default admin if no admin exists yet
    if not admin and request.username == "admin" and request.password == "admin123":
        admin = Admin(username="admin", password_hash="admin123")
        db.add(admin)
        db.commit()
        db.refresh(admin)

    if not admin or admin.password_hash != request.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    return {
        "access_token": f"bearer-token-{admin.username}",
        "token_type": "bearer",
        "username": admin.username
    }
