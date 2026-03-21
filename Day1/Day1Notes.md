# Backend Journey — Day 1 Notes
**22 March 2026 · Week 1 · Python Fundamentals + Git**

> 8 concepts · 17 exercises · ~150 lines of code · 5+ git commits

---

## Table of Contents
1. [Git & GitHub — From Zero](#1-git--github--from-zero)
2. [Comprehensions](#2-comprehensions)
3. [*args and **kwargs](#3-args-and-kwargs)
4. [Classes](#4-classes)
5. [Decorators](#5-decorators)
6. [Type Hints](#6-type-hints)
7. [Mini Project — ProductManager](#7-mini-project--productmanager)
8. [Common Mistakes Made Today](#8-common-mistakes-made-today)
9. [Quick Reference Cheat Sheet](#9-quick-reference-cheat-sheet)
10. [Day 2 Preview](#10-day-2-preview)

---

## 1. Git & GitHub — From Zero

Git is a time machine for your code. It tracks every change you make so you can go back to any previous version. GitHub is the website that stores your Git history online — so others can see it and you can't lose it.

**Key distinction:**
- **Git** — lives on your computer, tracks changes locally
- **GitHub** — lives on the internet, stores your code remotely

They are two separate things.

### Core concepts

| Term | What it means |
|------|--------------|
| Repository (repo) | A folder tracked by Git. Created with `git init`. |
| Commit | A snapshot of your code at a specific moment. Like saving a checkpoint in a game. |
| Staging area | Where you prepare files before committing. You choose exactly what goes into each snapshot. |
| Remote | A copy of your repo on GitHub. You push to it and pull from it. |
| Branch | A parallel version of your code. You'll use this more in Week 2+. |

### Setup commands — run once ever

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"

# Confirm it saved:
git config --list
```

### Starting a new project

```bash
mkdir backend-journey
cd backend-journey
git init                    # turns folder into a Git repo

# Create README.md, then:
git status                  # see what's untracked (shown in red)
git add README.md           # stage the file
git status                  # now shown in green — ready to commit
git commit -m "day 1: project setup and README"
```

### Connecting to GitHub and pushing

```bash
git remote add origin https://github.com/YOUR_USERNAME/backend-journey.git
git branch -M main
git push -u origin main

# After the first push, all future pushes are just:
git push
```

### The daily workflow — 5 commands used every single day

```bash
git status                            # what changed?
git add .                             # stage everything
git commit -m "descriptive message"   # take the snapshot
git push                              # upload to GitHub
git log --oneline                     # see your history
```

> **Good commit message rule:** Complete the sentence *"This commit will..."*
> - ✅ `"add login route"` / `"fix price validation bug"` / `"add type hints to Product class"`
> - ❌ `"stuff"` / `"changes"` / `"asdfgh"`

---

## 2. Comprehensions

Comprehensions are a concise way to build lists and dicts from other iterables. You will use these in every single FastAPI project — transforming database results, building response payloads, filtering data.

### List comprehensions

The verbose loop version:
```python
names = ["alice", "bob", "charlie"]
upper_names = []
for name in names:
    upper_names.append(name.upper())
```

The comprehension version — same result, one line:
```python
upper_names = [name.upper() for name in names]

# Pattern:
[expression  for  item  in  iterable]
```

With a filter condition:
```python
long_names = [name for name in names if len(name) > 3]

# Pattern:
[expression  for  item  in  iterable  if  condition]
```

Backend examples:
```python
# Filter slow API response times
response_times = [120, 340, 89, 210, 450, 95, 300]
slow = [t for t in response_times if t > 200]
# [340, 210, 450, 300]

# Clean messy usernames from a database
raw = ["  Alice ", "BOB  ", " Charlie"]
clean = [name.strip().lower() for name in raw]
# ["alice", "bob", "charlie"]
```

### Dict comprehensions

```python
# Pattern:
{key: value  for  item  in  iterable}

users = ["alice", "bob", "charlie"]
name_lengths = {user: len(user) for user in users}
# {"alice": 5, "bob": 3, "charlie": 7}

# Real backend example — build an id lookup table from DB results:
db_users = [
    {"id": 1, "name": "Alice"},
    {"id": 2, "name": "Bob"},
]
lookup = {u["id"]: u["name"] for u in db_users}
# {1: "Alice", 2: "Bob"}
# Now lookup[1] is instant — no looping needed
```

---

## 3. *args and **kwargs

These let functions accept a variable number of arguments. The `*` and `**` are the actual syntax — `args` and `kwargs` are just conventional names.

### `*args` — variable positional arguments

```python
def add(*args):
    return sum(args)   # args is a tuple inside the function

add(1, 2)        # 3
add(1, 2, 3, 4)  # 10

# Use when you don't know how many values are coming in
```

### `**kwargs` — variable keyword arguments

```python
def create_user(**kwargs):
    print(kwargs)   # kwargs is a regular dict inside the function

create_user(name="alice", age=25, role="admin")
# {"name": "alice", "age": 25, "role": "admin"}

# Real backend use — build a flexible API response:
def build_response(**kwargs) -> dict:
    kwargs.update({"success": True})   # inject a key
    return kwargs

build_response(data=[1, 2, 3], message="ok")
# {"data": [1, 2, 3], "message": "ok", "success": True}
```

### Both together

```python
def log(level, *args, **kwargs):
    print(f"[{level}]", args, kwargs)

log("INFO", "server started", port=8000, host="localhost")
# [INFO] ('server started',) {'port': 8000, 'host': 'localhost'}
```

> **Key rule:** `[]` and `None` are NOT the same thing.
> - `[]` means *"we looked and found nothing"* — a valid empty result
> - `None` means *"something doesn't exist or failed"* — a missing result
>
> Confusing them in API code causes frontend crashes. Always be explicit.

---

## 4. Classes

A class is a blueprint that bundles data and functions together into one object. In backend code, almost everything is a class — your models, your database manager, your router, your config.

### Basic class structure

```python
class User:
    def __init__(self, name: str, email: str, role: str) -> None:
        self.name = name     # instance attribute — unique per object
        self.email = email
        self.role = role

    def is_admin(self) -> bool:
        return self.role == "admin"

alice = User(name="Alice", email="alice@gmail.com", role="admin")
print(alice.name)        # "Alice"
print(alice.is_admin())  # True
```

`self` is always the first parameter of every method. It refers to the specific instance being used — it's how the method knows which object's data to read and write.

### Dunder (double underscore) methods

Python calls these automatically in specific situations. You define them to control how your objects behave.

```python
class Product:
    def __init__(self, name: str, price: float) -> None:
        self.name = name
        self.price = price

    def __repr__(self) -> str:
        # Called when you print() the object or inspect it in terminal
        # Without this: <__main__.Product object at 0x10f3a2d10>  (useless)
        # With this:    Product(name=Laptop, price=999.0)          (useful)
        return f"Product(name={self.name}, price={self.price})"

    def __eq__(self, other: object) -> bool:
        # Called when you do  product1 == product2
        if not isinstance(other, Product):
            return False
        return self.name == other.name
```

### Class attributes vs instance attributes

```python
class Product:
    total_products: int = 0    # class attribute — SHARED by all instances

    def __init__(self, name: str) -> None:
        self.name = name       # instance attribute — UNIQUE per object
        Product.total_products += 1

p1 = Product("Laptop")
p2 = Product("Mouse")
print(Product.total_products)  # 2 — shared across all instances
print(p1.name)                 # "Laptop" — only p1's
```

> **Python naming convention:** Always use `snake_case` — never `camelCase`.
> - ✅ `total_products`, `first_name`, `is_admin`
> - ❌ `totalProducts`, `firstName`, `isAdmin`
>
> The `_` prefix means internal — don't access from outside the class:
> `self._products = {}` means *"this is internal, hands off"*

---

## 5. Decorators

A decorator is a function that wraps another function to add behaviour before or after it runs — without changing the original function. This is one of the most powerful patterns in Python.

### How decorators work — from scratch

```python
# Without a decorator:
def get_users():
    return ["alice", "bob"]

# You want to log every call. You could add print() inside —
# but what if you have 50 functions? Write one decorator instead:

def log_call(func):
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        result = func(*args, **kwargs)   # runs the original function
        print(f"Done with {func.__name__}")
        return result
    return wrapper

@log_call
def get_users():
    return ["alice", "bob"]

# @log_call is just shorthand for:
# get_users = log_call(get_users)
```

### Three decorator patterns — know all three

```python
# Pattern 1 — simple decorator, no arguments
@log_call
def my_func(): ...
# means: my_func = log_call(my_func)
# define as: def log_call(func)

# Pattern 2 — decorator WITH arguments (one extra level of nesting)
@retry(times=3)
def my_func(): ...
# means: my_func = retry(times=3)(my_func)
# define as: def retry(times) -> decorator -> wrapper

# Pattern 3 — decorator as a class method (FastAPI uses this)
@app.get("/users")
def get_users(): ...
# means: get_users = app.get("/users")(get_users)
# same as Pattern 2 — app.get() takes path, returns a decorator
```

### Pattern 2 in full — decorator with arguments

```python
def retry(times: int):          # level 1 — takes the config
    def decorator(func):        # level 2 — takes the function
        def wrapper(*args, **kwargs):  # level 3 — runs every call
            for i in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"Attempt {i+1} failed. Retrying...")
                    last_error = e
            raise last_error    # only after ALL attempts fail
        return wrapper
    return decorator

@retry(times=3)
def unstable_api_call():
    ...
```

### The FastAPI connection — why decorators matter

```python
from fastapi import FastAPI
app = FastAPI()

@app.get("/users")         # app.get() takes the URL path
def get_users():           # returns a decorator that wraps this function
    return ["alice", "bob"] # and registers it as the handler for GET /users

# When a request hits GET /users:
# 1. FastAPI looks up the decorator-registered function for that path
# 2. Calls it
# 3. Returns the result as JSON

# You already built a mini version of this — the Router class below.
```

### Mini FastAPI — the Router class

```python
class Router:
    def __init__(self):
        self.routes: dict = {}

    def get(self, path: str):
        def decorator(func):
            self.routes[path] = func   # store function under the path
            return func
        return decorator

    def handle(self, path: str):
        if path in self.routes:
            return self.routes[path]()  # call the stored function
        return "404: route not found"

router = Router()

@router.get("/users")
def get_users():
    return ["alice", "bob"]

router.handle("/users")     # ["alice", "bob"]
router.handle("/unknown")   # "404: route not found"
```

This is literally what FastAPI does internally. `@app.get("/users")` registers your function exactly the same way.

---

## 6. Type Hints

Type hints let you declare what types a function expects and returns. Python does **not** enforce them at runtime — but tools like `mypy`, FastAPI, and Pydantic do. In backend code they are non-negotiable.

### Basic annotation syntax

```python
# Variables
name: str = "alice"
age: int = 25
price: float = 9.99
is_active: bool = True

# Functions — always annotate params AND return type
def greet(name: str) -> str:
    return "Hello " + name

# -> None when function returns nothing
def log_message(msg: str) -> None:
    print(msg)
```

### Collection types

```python
# List of a specific type
def get_usernames() -> list[str]:
    return ["alice", "bob"]

# Dict with typed keys and values
def get_scores() -> dict[str, int]:
    return {"alice": 95, "bob": 87}

# List of dicts — very common in API responses
def get_users() -> list[dict[str, str]]:
    return [{"name": "alice", "role": "admin"}]

# Always specify the inner type:
# ❌  list, dict, tuple       — too vague
# ✅  list[str], dict[str, int] — precise
```

### Optional — when a value might not exist

```python
# str | None means: returns a str OR None
# Use whenever something might not exist — DB lookups, optional fields

def get_user(user_id: int) -> dict | None:
    if user_id in fake_db:
        return fake_db[user_id]
    return None   # valid because return type allows None

# These three are identical:
from typing import Optional
def find(name: Optional[str]): ...
def find(name: str | None): ...    # modern style — preferred (Python 3.10+)

# RULE: Only use | None if the function can actually return None.
# A function that always returns a list → list[X], never list[X] | None
```

### Union — when a value can be one of multiple types

```python
def parse_user_id(id: int | str) -> int:
    try:
        return int(id)
    except ValueError:
        raise ValueError("Invalid user id")

parse_user_id(42)     # 42
parse_user_id("42")   # 42
parse_user_id("abc")  # raises ValueError
```

### Multi-line function signatures

```python
# When a function has 3+ params, break onto separate lines
# Every professional Python codebase does this

def create_order(
    user_id: int,
    products: list[str],
    discount_code: str | None
) -> dict:
    ...
```

### Running mypy — catch errors before runtime

```bash
pip install mypy
mypy your_file.py

# Target: "Success: no issues found"
# Run this before every commit
```

> **Why FastAPI needs type hints:**
> FastAPI reads your type hints at startup and validates every incoming request.
> If someone sends `age: "hello"` when your model expects `age: int`,
> FastAPI rejects it with a `422` error before your code even runs.
> Zero validation code written by you. That's the power of typed Python.

---

## 7. Mini Project — ProductManager

This project combined every concept from Day 1 into one working system. It mirrors the structure of a real API model layer — the same pattern you'll replace with FastAPI routes + Pydantic models in Week 3.

**Concepts used:** classes, `__repr__`, type hints, decorators, list comprehensions, dict comprehensions, `Optional` types, `**kwargs`, `setattr`/`hasattr`, Git commits.

### The full working code

```python
from datetime import datetime
from typing import Any


def log_call(fx):
    def wrapper(*args, **kwargs):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] {fx.__name__} called")
        return fx(*args, **kwargs)
    return wrapper


class Product:
    def __init__(self, id: int, name: str, price: float,
                 in_stock: bool, tags: list[str]) -> None:
        self.id = id
        self.name = name
        self.price = price
        self.in_stock = in_stock
        self.tags = tags

    def __repr__(self) -> str:
        return f"Product(id={self.id}, name={self.name}, price={self.price})"

    def to_dict(self) -> dict:
        # __dict__ is a built-in that returns all instance attributes as a dict
        return {k: v for k, v in self.__dict__.items()}

    def discount(self, percent: int) -> float:
        return self.price * (1 - percent / 100)


class ProductManager:
    def __init__(self) -> None:
        self._products: dict[int, Product] = {}  # dict not list — O(1) lookup by id
        self._next_id: int = 1

    @log_call
    def add_product(self, name: str, price: float,
                    in_stock: bool, tags: list[str]) -> Product:
        product = Product(self._next_id, name, price, in_stock, tags)
        self._products[self._next_id] = product
        self._next_id += 1
        return product   # don't forget to return it

    @log_call
    def get_product(self, id: int) -> Product | None:
        return self._products.get(id)  # .get() returns None if key missing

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
    def update_product(self, id: int, **kwargs: Any) -> Product | None:
        product = self.get_product(id)
        if not product:
            return None
        for key, value in kwargs.items():
            if hasattr(product, key):       # guard against fake/unknown fields
                setattr(product, key, value)
        return product

    @log_call
    def search(self, query: str) -> list[Product]:
        q = query.lower()
        return [
            p for p in self._products.values()
            if q in p.name.lower()          # 'in' not '==' — contains, not exact
        ]


if __name__ == "__main__":
    manager = ProductManager()

    p1 = manager.add_product("Laptop", 999.0, True, ["electronics", "computing"])
    p2 = manager.add_product("Mouse", 29.0, True, ["electronics"])
    p3 = manager.add_product("Desk", 349.0, False, ["furniture"])

    print(manager.list_products())
    print(manager.list_products(in_stock_only=True))
    print(manager.get_product(1))
    print(manager.get_product(99))            # None

    manager.update_product(1, price=899.0, name="Gaming Laptop")
    print(manager.get_product(1))

    print(manager.search("lap"))              # finds "Gaming Laptop"
    print(p1.to_dict())
    print(p2.discount(10))                    # 26.1

    manager.delete_product(2)
    print(manager.list_products())            # Laptop + Desk only
```

### Why dict over list for storage

```python
# List storage — O(n) to find by id, loops every time
products = [Product(1,...), Product(2,...), Product(3,...)]
found = next((p for p in products if p.id == target_id), None)  # slow

# Dict storage — O(1) to find by id, instant lookup
products = {1: Product(1,...), 2: Product(2,...), 3: Product(3,...)}
found = products.get(target_id)  # instant, regardless of size
```

This is a real backend design decision you'll make every day.

---

## 8. Common Mistakes Made Today

These are the exact mistakes made during Day 1 exercises — and the rule that prevents each one.

| Mistake | Why it's wrong | The rule |
|---------|---------------|----------|
| `"True"` instead of `True` | A string of 4 chars, not a boolean. Frontend `if` checks fail silently. | Always use the actual boolean type: `True` / `False` |
| `max(discounted, original)` in `discount()` | `max()` returns the bigger value — so the discount never applies. | Use `max(0.0, ...)` to floor at zero, not `max` with original. |
| `==` instead of `in` for search | `==` is exact match. `search("lap")` won't find `"Laptop"`. | Use `in` for contains: `if query in name.lower()` |
| `list[X] \| None` on filter functions | A filter always returns a list — even `[]` if nothing matches. | Only use `\| None` if the function can actually return `None`. |
| Decorator inside a class | Decorator doesn't use `self` — it's a standalone utility, not a method. | Standalone decorators live outside classes. |
| Missing `return` in `add_product` | Caller does `p1 = manager.add_product(...)` — gets `None`. | Always return what the return type annotation promises. |
| `totalProduct` (camelCase) | Python convention is `snake_case` for all variables and attributes. | Always use `total_products`, `first_name`, `is_admin`. |
| `def __repr__(self):` — no return type | mypy warns, and it's inconsistent with the rest of your typed code. | Every method needs `-> returntype`, including `__repr__ -> str`. |

---

## 9. Quick Reference Cheat Sheet

### Git commands

```bash
git init                            # start tracking a folder
git status                          # see what changed
git add .                           # stage all changes
git add filename.py                 # stage one file
git commit -m "message"             # save a snapshot
git push                            # upload to GitHub
git log --oneline                   # see commit history
git diff                            # see exact line changes
```

### Comprehension patterns

```python
# List comprehension
[expr for item in iterable]
[expr for item in iterable if condition]

# Dict comprehension
{key: value for item in iterable}
{key: value for item in iterable if condition}

# Set comprehension
{expr for item in iterable}
```

### Type hint patterns

```python
name: str                           # basic types
age: int
price: float
active: bool

tags: list[str]                     # collections — always parameterise
scores: dict[str, int]
point: tuple[float, float]

bio: str | None                     # optional — can be None
id: int | str                       # union — one of several types

def fn(x: int, y: str) -> bool:    # function signature
def fn(x: int) -> None:             # returns nothing
def fn(x: int) -> dict | None:     # might return None
```

### Decorator templates

```python
# Pattern 1 — no arguments
def my_decorator(func):
    def wrapper(*args, **kwargs):
        # before
        result = func(*args, **kwargs)
        # after
        return result
    return wrapper

# Pattern 2 — with arguments (three levels)
def my_decorator(arg):
    def decorator(func):
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        return wrapper
    return decorator
```

### Class template

```python
class MyClass:
    class_attr: int = 0             # shared by all instances

    def __init__(self, name: str) -> None:
        self.name = name            # unique per instance
        MyClass.class_attr += 1

    def __repr__(self) -> str:
        return f"MyClass(name={self.name})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, MyClass):
            return False
        return self.name == other.name

    def my_method(self, x: int) -> str:
        return f"{self.name}: {x}"
```

### setattr / hasattr

```python
# setattr — set an attribute by name (as a string)
setattr(product, "price", 899.0)
# same as: product.price = 899.0
# useful when the attribute name is a variable (e.g. from **kwargs)

# hasattr — check if an attribute exists before setting it
if hasattr(product, key):
    setattr(product, key, value)
# guards against adding fake/unknown attributes
```

---

## 10. Day 2 Preview — How the Web Works

Day 2 is zero Python. You need to understand what your API is actually doing before you build one.

| Topic | What you'll learn |
|-------|------------------|
| **HTTP** | The protocol that powers every API. Request + Response cycle, headers, body, JSON. |
| **Methods** | `GET` (read), `POST` (create), `PUT` (update), `DELETE` (remove), `PATCH` (partial update). |
| **Status codes** | `200 OK`, `201 Created`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`, `500 Server Error`. |
| **URL anatomy** | What happens when you type a URL — DNS, TCP handshake, HTTP request, server, response. |
| **Postman** | Install it. You'll use it to make real HTTP requests before writing a single route. |

> **Day 2 checkpoint:** By the end you should be able to answer without hesitation:
> *"What exactly happens between a user clicking a button and data appearing on screen?"*
> If you can answer that, you're ready for Week 2 — building your first API.

---

*End of Day 1 Notes — Backend Journey*