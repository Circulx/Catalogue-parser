from schemas import Product

class ValidatorService:
    @staticmethod
    def identify_missing_fields(product: Product) -> list[str]:
        # Start with the missing fields identified by the LLM (if any)
        # We assume product.missing_fields contains the list of fields that were 'required but missing'
        # We filter this list: keep only those that are STILL missing
        
        still_missing = set()
        
        # 1. Start with currently tracked missing fields
        candidates = product.missing_fields
        
        for field in candidates:
            is_present = False
            
            # Check 1: Is it a top-level attribute?
            # We use distinct check because 'specifications' is also an attribute but we want to check INSIDE it
            if hasattr(product, field) and field != "specifications":
                val = getattr(product, field)
                if val is not None and val != "":
                    is_present = True
            
            # Check 2: Is it inside specifications?
            elif field in product.specifications:
                val = product.specifications[field]
                if val is not None and val != "":
                    is_present = True
            
            # Special Alias Check: "Model Number" can be satisfied by "sku"
            elif field.lower() == "model number" and product.sku:
                 is_present = True
            
            # Case-insensitive check for specifications fallback?
            # e.g. missing "Color" but spec has "color".
            # For now, let's keep it exact as the extractor creates both.
            
            if not is_present:
                still_missing.add(field)
                
        # 2. Universal strict requirements (Always Re-validate)
        if not product.title:
            still_missing.add("title")
        if product.original_price is None:
            still_missing.add("original_price")

        return list(still_missing)

    @staticmethod
    def validate_product(product: Product) -> bool:
        if product.discounted_price and product.original_price:
            if product.discounted_price > product.original_price:
                # In a real app we might return an error, here we just return False validity
                return False
        return True
