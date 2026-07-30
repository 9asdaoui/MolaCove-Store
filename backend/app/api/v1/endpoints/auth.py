from datetime import timedelta, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from jose import jwt, JWTError

from app.core.config import settings
from app.core import security
from app.api import deps
from app.schemas.auth import Token, TokenPayload
from app.crud import crud_admin, crud_refresh_token
from app.db.models.admin import AdminUser

router = APIRouter()

@router.post("/login", response_model=Token)
async def login(
    db: AsyncSession = Depends(deps.get_db),
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    user = await crud_admin.get_by_email(db, email=form_data.username)
    if not user or not security.verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    elif not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")

    await crud_admin.update_last_login(db, user)

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        user.id, expires_delta=access_token_expires
    )
    
    refresh_token_expires = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_token = security.create_refresh_token(
        user.id, expires_delta=refresh_token_expires
    )
    
    # Store refresh token hash in db
    token_hash = security.get_password_hash(refresh_token)
    expires_at = datetime.utcnow() + refresh_token_expires
    await crud_refresh_token.create(db, user.id, token_hash, expires_at)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }

@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_token: str,
    db: AsyncSession = Depends(deps.get_db),
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = security.decode_token(refresh_token)
        user_id = payload.get("sub")
        token_type = payload.get("type")
        if user_id is None or token_type != "refresh":
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    user = await db.get(AdminUser, int(user_id))
    if not user or not user.is_active:
        raise credentials_exception
        
    # We should really look up the refresh_token hash in DB, but since it's a raw string passed in,
    # we'd need to compare hashes. Passlib verify takes time. A common pattern is to just decode it.
    # The prompt says: "validate refresh token against refresh_tokens table — not revoked, not expired"
    # To find it, maybe we don't hash the whole JWT, just store its jti or the raw token.
    # Wait, the schema has `token_hash = sa.String(255)`. Hashing a JWT with bcrypt means we have to check every row for this user.
    # Let's do that for this user.
    from sqlalchemy import select
    from app.db.models.admin import RefreshToken
    stmt = select(RefreshToken).where(RefreshToken.admin_user_id == user.id).where(RefreshToken.revoked_at == None)
    result = await db.execute(stmt)
    db_tokens = result.scalars().all()
    
    valid_token_row = None
    for token_row in db_tokens:
        if token_row.expires_at < datetime.utcnow():
            continue
        if security.verify_password(refresh_token, token_row.token_hash):
            valid_token_row = token_row
            break
            
    if not valid_token_row:
        raise credentials_exception
        
    # Issue new access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        user.id, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token, # keeping the same refresh token
        "token_type": "bearer",
    }

@router.post("/logout")
async def logout(
    refresh_token: str,
    db: AsyncSession = Depends(deps.get_db),
    current_user: AdminUser = Depends(deps.get_current_admin_user)
):
    from sqlalchemy import select
    from app.db.models.admin import RefreshToken
    stmt = select(RefreshToken).where(RefreshToken.admin_user_id == current_user.id).where(RefreshToken.revoked_at == None)
    result = await db.execute(stmt)
    db_tokens = result.scalars().all()
    
    for token_row in db_tokens:
        if security.verify_password(refresh_token, token_row.token_hash):
            await crud_refresh_token.revoke(db, token_row)
            return {"msg": "Successfully logged out"}
            
    raise HTTPException(status_code=400, detail="Invalid refresh token")
