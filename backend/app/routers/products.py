from fastapi import APIRouter, UploadFile, File, HTTPException
from services.extractor import ExtractorService
from services.image_gen import ImageGenService
from services.validator import ValidatorService
from models import add_product, get_products, get_product, update_product, clear_products
from schemas import Product

router = APIRouter()

@router.post("/upload-catalogue")
async def upload_catalogue(file: UploadFile = File(...)):
    # 1. Clear old data for demo
    clear_products()
    
    # 2. Extract
    data = await ExtractorService.process_file(file)
    extracted_list = data.get("products", [])
    
    # 3. Store & Validate
    created_products = []
    for p_data in extracted_list:
        # Sanitize incoming data to match schema
        # e.g. ensure missing fields are null or whatever
        new_p = add_product(p_data)
        
        # Initial Validation
        missing = ValidatorService.identify_missing_fields(new_p)
        new_p.missing_fields = missing
        if not missing:
            new_p.status = "ready"
        
        update_product(new_p.id, new_p.dict())
        created_products.append(new_p)
        
    return {"message": f"Extracted {len(created_products)} products", "products": created_products}

@router.get("/products")
def list_products():
    return get_products()

@router.post("/generate-image/{product_id}")
def generate_product_image(product_id: int):
    p = get_product(product_id)
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")
    
    prompt = f"{p.title} {p.description or ''}"
    image_url = ImageGenService.generate_image(prompt)
    
    # Update product
    p.image_url = image_url
    
    # Re-validate
    missing = ValidatorService.identify_missing_fields(p)
    p.missing_fields = missing
    if not missing:
        p.status = "ready"
    
    update_product(p.id, p.dict())
    
    return p.dict()
