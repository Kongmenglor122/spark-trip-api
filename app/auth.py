from fastapi import Depends, APIRouter, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import httpx
from app.config import SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY

router = APIRouter()
bearer = HTTPBearer()

def get_current_driver_profile(auth: HTTPAuthorizationCredentials = Depends(bearer)) -> dict:
    headers = {
        "apikey": f"{SUPABASE_PUBLISHABLE_KEY}",
        "Authorization": f"{auth.scheme} {auth.credentials}"
    }
    try: 
        response = httpx.get(
            f"{SUPABASE_URL}/auth/v1/user",
            headers=headers,
            timeout=5.0
        )
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=503,
            detail="Could not reach the authentication service",
        ) from exc


    if response.status_code == 200:
        return response.json()

    if response.status_code in (401, 403):
        raise HTTPException(
            status_code=401,
            detail="Invalid Token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    raise HTTPException(status_code=502, detail="Unexpected response from Supabase")

@router.get("/me")
def get_me(profile: dict = Depends(get_current_driver_profile)):
    return profile

def get_current_driver(profile: dict = Depends(get_current_driver_profile)) -> str:
    return profile["id"]
