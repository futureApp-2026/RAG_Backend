from pydantic import BaseModel,  Field
from datetime import datetime
from typing import Optional


class UserBase(BaseModel):
    """Base schema for User"""
    name: str = Field(..., min_length=1, max_length=100)
    username: str = Field(..., min_length=3, max_length=50)
    role: str = Field(..., pattern="^(admin|doctor|patient)$")


class UserCreate(UserBase):
    """Schema for creating a new user"""
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    """Schema for updating user"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    password: Optional[str] = Field(None, min_length=8)
    isactive: Optional[bool] = None


class UserInDB(UserBase):
    """Schema for user stored in database"""
    id: int
    isactive: bool
    isdeleted: bool
    createddate: datetime
    updateddate: Optional[datetime]
    deleteddate: Optional[datetime]
    
    class Config:
        from_attributes = True


class UserResponse(UserBase):
    """Schema for user response (without password)"""
    id: int
    isactive: bool
    createddate: datetime
    
    class Config:
        from_attributes = True


# Token schemas
class Token(BaseModel):
    """Schema for JWT token response"""
    access_token: str
    token_type: str
    role: str
    user_id: int
    name: str


class TokenData(BaseModel):
    """Schema for token payload data"""
    username: Optional[str] = None
    user_id: Optional[int] = None
    role: Optional[str] = None


class LoginRequest(BaseModel):
    """Schema for login request"""
    username: str
    password: str