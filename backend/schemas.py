from datetime import datetime
from typing import List

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    is_admin: bool


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str = ""
    price: float = Field(gt=0)
    stock: int = Field(ge=0)


class ProductOut(BaseModel):
    id: int
    name: str
    description: str
    price: float
    stock: int


class CartAddRequest(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class CartItemOut(BaseModel):
    id: int
    product_id: int
    product_name: str
    price: float
    quantity: int
    subtotal: float


class CartOut(BaseModel):
    items: List[CartItemOut]
    total: float


class OrderCreateRequest(BaseModel):
    full_name: str = Field(min_length=1, max_length=120)
    phone: str = Field(min_length=1, max_length=40)
    address: str = Field(min_length=1, max_length=255)
    city: str = Field(min_length=1, max_length=120)
    postal_code: str = Field(min_length=1, max_length=30)


class OrderItemOut(BaseModel):
    product_id: int | None
    product_name: str
    price: float
    quantity: int


class OrderOut(BaseModel):
    id: int
    total: float
    status: str
    created_at: datetime
    full_name: str
    phone: str
    address: str
    city: str
    postal_code: str
    items: List[OrderItemOut]


class AdminOrderOut(OrderOut):
    user_name: str
    user_email: str


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


class ChatSource(BaseModel):
    manual_name: str
    section: str
    download_url: str


class ChatResponse(BaseModel):
    answer: str
    sources: List[ChatSource] = []
