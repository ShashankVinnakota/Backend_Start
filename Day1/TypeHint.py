from __future__ import annotations
from typing import Union

def create_user(name : str, email : str, age:int , is_admin:bool) -> dict:
    return {
        "name": name,
        "email": email,
        "age": age,
        "is_admin": is_admin
    }
def get_user_by_id(id : int) -> dict | None:
    return fake_db.get(id)

def filter_products(products : list[dict], max_price : float)->  list[dict] | None :
    return [p for p in products if p["price"] <= max_price]


def parse_user_id(id : Union[ str , int]) -> int:
    try:
        return int(id)
    except ValueError:
        raise ValueError("Invalid user ID")



fake_db = {
    1: {"name": "Alice", "role": "admin"},
    2: {"name": "Bob",   "role": "user"},
}

get_user_by_id(1)

def create_order(user_id :  int , products : list, discount_code : int) -> dict:
    order = {
        "user_id": user_id,
        "products": products,
        "discount_code": discount_code,
        "total_items": len(products)
    }
    return order