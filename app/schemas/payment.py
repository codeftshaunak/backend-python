from pydantic import BaseModel, validator
from typing import Optional, Dict, Any
from decimal import Decimal

class PaymentCreate(BaseModel):
    amount: float
    currency: str = "usd"
    payment_method_id: Optional[str] = None
    customer_id: Optional[str] = None
    description: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

    @validator('amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('Amount must be greater than 0')
        return v

    @validator('currency')
    def validate_currency(cls, v):
        allowed_currencies = ['usd', 'eur', 'gbp']
        if v.lower() not in allowed_currencies:
            raise ValueError(f'Currency must be one of: {allowed_currencies}')
        return v.lower()

class PaymentIntent(BaseModel):
    amount: float
    currency: str = "usd"
    automatic_payment_methods: bool = True
    metadata: Optional[Dict[str, Any]] = None

class SetupIntent(BaseModel):
    customer_id: str
    payment_method_types: list = ["card"]

class TransferCreate(BaseModel):
    amount: float
    destination_account: str
    currency: str = "usd"
    metadata: Optional[Dict[str, Any]] = None

    @validator('amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('Amount must be greater than 0')
        return v

class ConnectedAccount(BaseModel):
    country: str
    type: str = "express"
    email: Optional[str] = None

class AccountLink(BaseModel):
    account_id: str
    refresh_url: str
    return_url: str

# Response schemas
class PaymentResponse(BaseModel):
    id: str
    amount: float
    currency: str
    status: str
    created_at: str

class BalanceResponse(BaseModel):
    available_balance: float
    pending_balance: float
    total_earned: float
    total_withdrawn: float