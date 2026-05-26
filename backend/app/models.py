from typing import List, Dict
from schemas import Product


products_db: Dict[int, Product] = {}
next_id = 1

def get_products():
    return list(products_db.values())

def get_product(id: int):
    return products_db.get(id)

def add_product(product_data: dict):
    global next_id
    # Ensure ID is set
    p = Product(id=next_id, **product_data)
    products_db[next_id] = p
    next_id += 1
    return p

def update_product(id: int, updates: dict):
    if id in products_db:
        p = products_db[id]
        # Update fields
        updated_data = p.dict()
        updated_data.update(updates)
        new_p = Product(**updated_data)
        products_db[id] = new_p
        return new_p
    return None

def clear_products():
    global next_id
    products_db.clear()
    next_id = 1
