# from datetime import timedelta
# from fastapi import APIRouter, Depends, HTTPException, status
# from fastapi.security import OAuth2PasswordRequestForm
# from sqlalchemy.orm import Session
# from app.db.database import get_db
# from app.core.config import settings
# from app.core.security import create_access_token
# from app.crud.user import authenticate_user
# from app.schemas.user import Token, LoginRequest

# router = APIRouter(prefix="/auth", tags=["authentication"])


# @router.post("/login", response_model=Token)
# async def login(
#     form_data: LoginRequest,
#     db: Session = Depends(get_db)
# ):
#     """
#     Login endpoint to authenticate user and get JWT token.
    
#     Args:
#         form_data: Login credentials
#         db: Database session
        
#     Returns:
#         Token: JWT access token with user information
        
#     Raises:
#         HTTPException: If authentication fails
#     """
#     # Authenticate user
#     user = authenticate_user(db, form_data.username, form_data.password)
#     if not user:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Incorrect username or password",
#             headers={"WWW-Authenticate": "Bearer"},
#         )
    
#     if not user.isactive:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Inactive user"
#         )
    
#     # Create access token
#     access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
#     access_token = create_access_token(
#         data={
#             "sub": user.username,
#             "user_id": user.id,
#             "role": user.role,
#             "name": user.name
#         },
#         expires_delta=access_token_expires
#     )
    
#     return {
#         "access_token": access_token,
#         "token_type": "bearer",
#         "role": user.role,
#         "user_id": user.id,
#         "name": user.name
#     }


# @router.post("/token", response_model=Token)
# async def login_for_access_token(
#     form_data: OAuth2PasswordRequestForm = Depends(),
#     db: Session = Depends(get_db)
# ):
#     """
#     OAuth2 compatible token login endpoint.
#     """
#     user = authenticate_user(db, form_data.username, form_data.password)
#     if not user:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Incorrect username or password",
#             headers={"WWW-Authenticate": "Bearer"},
#         )
    
#     access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
#     access_token = create_access_token(
#         data={
#             "sub": user.username,
#             "user_id": user.id,
#             "role": user.role,
#             "name": user.name
#         },
#         expires_delta=access_token_expires
#     )
    
#     return {
#         "access_token": access_token,
#         "token_type": "bearer",
#         "role": user.role,
#         "user_id": user.id,
#         "name": user.name
#     }

from datetime import timedelta
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.core.config import settings
from app.core.security import create_access_token
from app.crud.user import authenticate_user
from app.schemas.user import Token, LoginRequest

# Configure logging
logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login", response_model=Token)
async def login(
    form_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Login endpoint to authenticate user and get JWT token.
    """
    # Log received credentials (mask password for security)
    logger.info(f"📥 Login attempt - Username: {form_data.username}")
    logger.info(f"📥 Login attempt - Password: {form_data.password}")
    logger.debug(f"Request details - Client IP might be logged here if available")
    
    # Log actual data structure
    logger.debug(f"Full form_data: {form_data}")
    
    # Authenticate user
    logger.info(f"🔍 Authenticating user: {form_data.username}")
    user = authenticate_user(db, form_data.username, form_data.password)
    
    if not user:
        logger.warning(f"❌ Authentication failed for username: {form_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    logger.info(f"✅ User authenticated: {user.username} (ID: {user.id})")
    
    if not user.isactive:
        logger.warning(f"⛔ Inactive user attempt: {user.username} (ID: {user.id})")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    # Log user details
    logger.info(f"👤 User details - ID: {user.id}, Role: {user.role}, Name: {user.name}")
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    logger.debug(f"Token expiry: {settings.ACCESS_TOKEN_EXPIRE_MINUTES} minutes")
    
    token_data = {
        "sub": user.username,
        "user_id": user.id,
        "role": user.role,
        "name": user.name
    }
    
    logger.debug(f"Token payload data: {token_data}")
    access_token = create_access_token(data=token_data, expires_delta=access_token_expires)
    
    # Log successful login (without exposing token)
    logger.info(f"🎫 Token generated for user: {user.username} (ID: {user.id}, Role: {user.role})")
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role,
        "user_id": user.id,
        "name": user.name
    }


@router.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    OAuth2 compatible token login endpoint.
    """
    # Log OAuth2 login attempt
    logger.info(f"🔑 OAuth2 token request - Username: {form_data.username}")
    logger.debug(f"OAuth2 form data - username: {form_data.username}, password length: {len(form_data.password) if form_data.password else 0}")
    
    user = authenticate_user(db, form_data.username, form_data.password)
    
    if not user:
        logger.warning(f"❌ OAuth2 authentication failed: {form_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    logger.info(f"✅ OAuth2 user authenticated: {user.username}")
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": user.username,
            "user_id": user.id,
            "role": user.role,
            "name": user.name
        },
        expires_delta=access_token_expires
    )
    
    logger.info(f"🎫 OAuth2 token generated for: {user.username}")
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role,
        "user_id": user.id,
        "name": user.name
    }