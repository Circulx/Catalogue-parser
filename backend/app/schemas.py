from typing import List, Optional, Dict, Union
from pydantic import BaseModel, Field

class ProductBase(BaseModel):
    title: str
    category: Optional[str] = None
    brand: Optional[str] = None
    sku: Optional[str] = None
    description: Optional[str] = None
    original_price: Optional[float] = None
    discounted_price: Optional[float] = None
    stock_quantity: Optional[int] = None
    specifications: Dict[str, Union[str, int, float, bool]] = Field(default_factory=dict)
    image_url: Optional[str] = None

class Product(ProductBase):
    id: int
    missing_fields: List[str] = []
    status: str = "incomplete"  # incomplete, ready

class ExtractionResponse(BaseModel):
    products: List[ProductBase]

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    product_id: Optional[int] = None

class ImageGenRequest(BaseModel):
    prompt: str
    product_id: int
