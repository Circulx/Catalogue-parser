from fastapi import APIRouter, HTTPException
from schemas import ChatRequest, Product
from models import get_product, get_products, update_product
from services.llm import LLMService
from services.validator import ValidatorService

router = APIRouter()

@router.post("/chat")
async def chat(request: ChatRequest):
    """
    Handles chat interaction.
    If product_id is provided, we contextually update that product.
    Otherwise we might be looking for the 'current' incomplete product.
    """
    # Find the active product (the first incomplete one, or the requested one)
    target_product = None
    if request.product_id:
        target_product = get_product(request.product_id)
    else:
        # Find first incomplete
        all_p = get_products()
        for p in all_p:
            if p.status == "incomplete":
                target_product = p
                break
    
    if not target_product:
        return {"response": "All products are ready to publish! Good job."}

    # 1. Did the user provide information?
    # We try to extract info from the message based on missing fields
    if request.message:
        extracted_updates = LLMService.extract_fields_from_chat(request.message, target_product.missing_fields)
        
        if extracted_updates:
            # Apply updates
            # Apply updates in memory first to check validation
            current_data = target_product.dict()
            
            # Handle specifications merge explicitly
            if "specifications" in extracted_updates:
                new_specs = extracted_updates.pop("specifications")
                if new_specs:
                    current_specs = current_data.get("specifications") or {}
                    current_specs.update(new_specs)
                    current_data["specifications"] = current_specs
            
            # Update the rest of the fields
            current_data.update(extracted_updates)
            
            # Create a temporary product to validate
            # (We need to handle the case where current_data might need validation before creating Product, but here we assume it's safe-ish)
            temp_product = Product(**current_data)
            
            # Re-validate
            new_missing = ValidatorService.identify_missing_fields(temp_product)
            new_status = "ready" if not new_missing else "incomplete"
            
            # inject validaton results into updates
            current_data["missing_fields"] = new_missing
            current_data["status"] = new_status
            
            # Save EVERYTHING to DB
            updated_p = update_product(target_product.id, current_data)
            target_product = updated_p

    # 2. Generate Bot Response
    # If the product became ready just now, we might want to automatically switch context to the next one
    # But for this simple request/response, we'll respond about the current state.
    
    if target_product.status == "ready":
        # Check if there's *another* incomplete product
        next_p = None
        all_p = get_products()
        for p in all_p:
            if p.status == "incomplete" and p.id != target_product.id:
                next_p = p
                break
        
        if next_p:
            return {"response": f"Product {target_product.title} is now ready! Moving on to {next_p.title}. I need: {', '.join(next_p.missing_fields)}"}
        else:
            return {"response": f"Product {target_product.title} is ready! All products are complete."}

    # Still missing fields on current product
    # Filter out image_url from the list of fields we ask the USER for, 
    # since they can just click "Generate".
    ask_user_fields = [f for f in target_product.missing_fields if f != "image_url"]
    
    # Also mask it in the context so LLM doesn't see it as a "problem"
    context_data = target_product.dict()
    if "image_url" in context_data:
        del context_data["image_url"]

    response_text = LLMService.generate_chat_response(
        context_data,
        ask_user_fields, # Pass filtered list
        request.message
    )
    
    return {
        "response": response_text,
        "product_update": target_product.dict()
    }
