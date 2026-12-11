from fastapi import APIRouter, HTTPException, status

from app.db.supabase_client import get_supabase_client
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest):
    client = get_supabase_client()
    try:
        res = client.auth.sign_up({"email": payload.email, "password": payload.password})
        user = getattr(res, "user", None)
        session = getattr(res, "session", None)
        if not user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Registration failed.")

        # Mirror user into public users table
        admin_db = get_supabase_client(use_service_role=True)
        admin_db.table("users").upsert({"id": str(user.id), "email": payload.email}).execute()

        return AuthResponse(
            user_id=str(user.id),
            email=payload.email,
            access_token=session.access_token if session else "",
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest):
    client = get_supabase_client()
    try:
        res = client.auth.sign_in_with_password({"email": payload.email, "password": payload.password})
        user = getattr(res, "user", None)
        session = getattr(res, "session", None)
        if not user or not session:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials.")
        return AuthResponse(
            user_id=str(user.id),
            email=user.email or payload.email,
            access_token=session.access_token,
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
