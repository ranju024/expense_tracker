from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict
from typing import List

# User Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# Expense Schemas
class ExpenseCreate(BaseModel):
    amount: float
    category: str
    is_paid: bool = True
    description: Optional[str] = None

class ExpenseUpdate(BaseModel):
    amount: Optional[float] = None
    category: Optional[str] = None
    is_paid: Optional[bool] = None
    description: Optional[str] = None

class ExpenseResponse(BaseModel):
    # for every non-optional attribute you need to provide value 
    # and that's exactly why we make them all Optional in a PATCH schema. 
    # so user can send just the fields they want to change
    id: int
    amount: float
    category: str
    description: Optional[str] = None
    is_paid: bool
    created_at: datetime
    owner_id: int

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None