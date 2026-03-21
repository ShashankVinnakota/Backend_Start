from __future__ import annotations

from datetime import datetime

def log_call(fx):
        def wrapper(*args, **kwargs):
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] {fx.__name__} called")
            return fx(*args, **kwargs)
        return wrapper
    
class Product:
    
    def __init__(self , id: int,name: str,price: float,in_stock: bool,tags: list[str]):
        self.id = id
        self.name = name
        self.price = price
        self.in_stock = in_stock
        self.tags = tags
        
    def __repr__(self) -> str:
        return f"Product(id = {self.id} , name = {self.name} , price = {self.price})"
    
    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}

    def discount(self , percent: int) -> float:
        discounted_price = self.price * (1 - percent / 100)
        return min(discounted_price , self.price)
    


class ProductManager:
    
    def __init__(self) -> None:
        self._products: dict[int, Product] = {}
        self._next_id: int = 1

    @log_call
    def add_product(self, name: str, price: float,in_stock: bool, tags: list[str]) -> Product:
        self._products[self._next_id] = Product(self._next_id, name, price, in_stock, tags)
        self._next_id +=1 
        return self._products[self._next_id - 1]
    

    @log_call
    def get_product(self, id: int) -> Product | None:
        if id in self._products:
            return self._products[id]
        return None
    

    @log_call
    def list_products(self, in_stock_only: bool = False) -> list[Product]:
        if in_stock_only:
            return [p for p in self._products.values() if p.in_stock]
        return list(self._products.values())

    @log_call
    def delete_product(self, id: int) -> bool:
        if id in self._products:
            self._products.pop(id)
            return True
        return False
    

    @log_call
    def update_product(self, id: int, **kwargs) -> Product | None:
        product = self.get_product(id)
        if not product:
            return None
            
        for key, value in kwargs.items():
            if hasattr(product, key):
                setattr(product, key, value)
        return product
    
    @log_call
    def search(self, query: str) -> list[Product]:
        q = query.lower() 
        return [ p for p in self._products.values() if q in p.name.lower() ]
    
    
if __name__ == "__main__":
    manager = ProductManager()

    p1 = manager.add_product("Laptop", 999.0, True, ["electronics", "computing"])
    p2 = manager.add_product("Mouse", 29.0, True, ["electronics"])
    p3 = manager.add_product("Desk", 349.0, False, ["furniture"])

    print("\n--- all products ---")
    print(manager.list_products())

    print("\n--- in stock only ---")
    print(manager.list_products(in_stock_only=True))

    print("\n--- get product 1 ---")
    print(manager.get_product(1))

    print("\n--- get product 99 ---")
    print(manager.get_product(99))

    print("\n--- update product 1 ---")
    manager.update_product(1, price=899.0, name="Gaming Laptop")
    print(manager.get_product(1))

    print("\n--- search 'lap' ---")
    print(manager.search("lap"))

    print("\n--- to_dict ---")
    print(p1.to_dict())

    print("\n--- discount 10% ---")
    print(p2.discount(10))

    print("\n--- delete product 2 ---")
    manager.delete_product(2)
    print(manager.list_products())