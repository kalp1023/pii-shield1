from datetime import timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User, UserRole
from app.utils.security import (
    verify_password, 
    get_password_hash, 
    create_access_token,
    decode_access_token
)
from app.config import get_settings

settings = get_settings()
router = APIRouter(prefix="/auth", tags=["authentication"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# ==================== Pydantic Models ====================

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    role: UserRole = UserRole.STANDARD


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: UserRole
    is_active: int
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


class UserLogin(BaseModel):
    username: str
    password: str


# ==================== Helper Functions ====================

def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """Get user by username."""
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get user by email."""
    return db.query(User).filter(User.email == email).first()


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """Authenticate user with username and password."""
    user = get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    if not user.is_active:
        return None
    return user


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Get current user from JWT token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    username: str = payload.get("sub")
    if username is None:
        raise credentials_exception
    
    user = get_user_by_username(db, username)
    if user is None:
        raise credentials_exception
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Ensure user is active."""
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


async def get_current_admin(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Ensure user is admin."""
    if not current_user.is_admin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


# ==================== Endpoints ====================

@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """Login and get access token."""
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role.value},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }


@router.post("/register", response_model=UserResponse)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)  # Only admins can register users
):
    """Register a new user (admin only)."""
    # Check if username exists
    if get_user_by_username(db, user_data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Check if email exists
    if get_user_by_email(db, user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_password,
        role=user_data.role
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_active_user)):
    """Get current user info."""
    return current_user


@router.post("/change-password")
def change_password(
    old_password: str,
    new_password: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Change user password."""
    if not verify_password(old_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect old password"
        )
    
    current_user.hashed_password = get_password_hash(new_password)
    db.commit()
    
    return {"message": "Password changed successfully"}


# ==================== OTP Verification ====================

import random
import string
from datetime import datetime, timedelta

# In-memory OTP store (use Redis in production)
otp_store = {}

class OTPRequest(BaseModel):
    email: str

class OTPVerify(BaseModel):
    email: str
    otp: str

# Email service function
def send_otp_email(to_email: str, otp: str, username: str) -> bool:
    """Send OTP email using SendGrid."""
    if not settings.EMAIL_ENABLED or not settings.SENDGRID_API_KEY:
        # Email not configured, return True to allow demo mode
        return False
    
    try:
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail
        
        message = Mail(
            from_email=settings.SENDGRID_FROM_EMAIL,
            to_emails=to_email,
            subject='Your PII Shield Security Code',
            html_content=f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <div style="background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%); padding: 30px; text-align: center;">
                    <h1 style="color: white; margin: 0;">🔒 PII Shield</h1>
                </div>
                <div style="padding: 30px; background: #f8fafc;">
                    <h2 style="color: #1e293b;">Security Verification Code</h2>
                    <p style="color: #64748b;">Hello {username},</p>
                    <p style="color: #64748b;">Your one-time security code is:</p>
                    <div style="background: white; border: 2px solid #06b6d4; border-radius: 12px; padding: 20px; text-align: center; margin: 20px 0;">
                        <span style="font-size: 32px; font-weight: bold; color: #06b6d4; letter-spacing: 8px;">{otp}</span>
                    </div>
                    <p style="color: #64748b;">This code will expire in <strong>10 minutes</strong>.</p>
                    <p style="color: #94a3b8; font-size: 12px;">If you didn't request this code, please ignore this email.</p>
                </div>
            </div>
            """
        )
        
        sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
        response = sg.send(message)
        return response.status_code == 202
    except Exception as e:
        print(f"Email sending failed: {e}")
        return False

@router.post("/otp/send")
def send_otp(request: OTPRequest, db: Session = Depends(get_db)):
    """Send OTP to user email."""
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Generate 6-digit OTP
    otp = ''.join(random.choices(string.digits, k=6))
    
    # Store OTP with expiry (10 minutes)
    otp_store[request.email] = {
        'otp': otp,
        'expiry': datetime.utcnow() + timedelta(minutes=10),
        'attempts': 0
    }
    
    # Try to send email
    email_sent = send_otp_email(request.email, otp, user.username)
    
    if email_sent:
        return {
            "message": "OTP sent successfully to your email",
            "expires_in": "10 minutes"
        }
    else:
        # Demo mode - return OTP in response
        return {
            "message": "OTP generated (Email not configured - demo mode)",
            "otp": otp,
            "expires_in": "10 minutes",
            "note": "To enable email, configure SENDGRID_API_KEY in environment"
        }

@router.post("/otp/verify")
def verify_otp(request: OTPVerify):
    """Verify OTP code."""
    if request.email not in otp_store:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP not found or expired"
        )
    
    otp_data = otp_store[request.email]
    
    # Check expiry
    if datetime.utcnow() > otp_data['expiry']:
        del otp_store[request.email]
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP expired"
        )
    
    # Check attempts
    if otp_data['attempts'] >= 3:
        del otp_store[request.email]
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Too many failed attempts. Please request new OTP."
        )
    
    # Verify OTP
    if otp_data['otp'] != request.otp:
        otp_data['attempts'] += 1
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP"
        )
    
    # OTP verified - clean up
    del otp_store[request.email]
    
    return {"message": "OTP verified successfully", "verified": True}


# ==================== reCAPTCHA Verification ====================

import requests as http_requests

class RecaptchaVerify(BaseModel):
    token: str

@router.post("/recaptcha/verify")
def verify_recaptcha(request: RecaptchaVerify):
    """Verify Google reCAPTCHA token."""
    # Get secret key from environment variable
    secret_key = settings.RECAPTCHA_SECRET_KEY
    
    if not secret_key:
        # Skip verification if no secret key configured
        return {"success": True, "message": "reCAPTCHA verification skipped"}
    
    # Verify with Google
    verify_url = "https://www.google.com/recaptcha/api/siteverify"
    payload = {
        'secret': secret_key,
        'response': request.token
    }
    
    try:
        response = http_requests.post(verify_url, data=payload)
        result = response.json()
        
        if result.get('success'):
            return {
                "success": True,
                "message": "reCAPTCHA verified",
                "score": result.get('score', 0)
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="reCAPTCHA verification failed"
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"reCAPTCHA verification error: {str(e)}"
        )
