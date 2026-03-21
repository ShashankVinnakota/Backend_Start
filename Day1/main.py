
import random

class Product:
    totalProduct: int = 0
    def __init__(self,name: str, price: float, in_stock: bool):
        self.name = name
        self.price = price
        self.in_stock = in_stock
        Product.totalProduct += 1
        
    
    def validate_price(fx):
            def wrapper(price : float, *args, **kwargs):
                if price < 0:
                    raise ValueError("Price cannot be negative")
                return fx(price, *args, **kwargs)
            return wrapper
    
    def __repr__(self):
        return f"Product(name={self.name}, price={self.price})"
    
    def discount(self, percent: int) -> float:
        discounted_price = self.price * (1 - percent / 100)
        return discounted_price
    
    @validate_price
    def create_product(price: float, name: str):
        return {"name": name, "price": price}
    def retry(fx):
        def decorator(*args, **kwargs):
            for i in range(3):
                try:
                    return fx(*args,**kwargs)
                except:
                    print(f"Attempt {i+1} failed. Retrying...")
                raise Exception("All attempts failed")
        return decorator
    
    @retry(times=3)
    def unstable_api_call():
        if random.random() < 0.7: 
            raise ConnectionError("API down")
        return "success"
    
p = Product("Laptop", 999, True)
print(p)  


















class Router:
    
    def __init__(self):
        self.routes = dict()
    
    def get(self,path : str):
        
        def decorator(func):
            self.routes[path] = func
            return func
        
        return decorator
    
    def handle(self , path:str ):
        if path in self.routes:
            return self.routes[path]()
        else:
            return "404 Not Found"
    
router = Router()

@router.get("/users")
def get_users():
    return ["alice", "bob"]

@router.get("/products")
def get_products():
    return ["laptop", "mouse"]

router.handle("/users")     
router.handle("/products")  
router.handle("/unknown")
    