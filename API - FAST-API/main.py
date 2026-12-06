
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal, Optional
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from passlib.context import CryptContext



# SILAHKAN DI CLONE DAN DI RUN UNTUK MENCOBA API INI. JANGAN LUPA UNTUK MENGGANTI SECRET_KEY DENGAN KEY YANG LEBIH AMAN.
#SAYA AKAN CEK DIPERTEMUAN SELANJUTNYA DAN SAYA BERHARAP SEMUA SUDAH BISA MENGGUNAKAN FASTAPI DAN JWT UNTUK AUTENTIKASI DAN CRUD.
# FASTAPI
app = FastAPI(
    title="FastAPI CRUD + JWT",
    version="1.0.0"
)
# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1|0\.0\.0\.0)(:\d+)?",
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:5173",
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://localhost:8080",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# JWT CONFIGURATION
SECRET_KEY = "rahasia_super_aman_ganti_dengan_key_acak"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
# PASSWORD HASH
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)
# HTTP BEARER
security = HTTPBearer()
# MODEL DATA
class Item(BaseModel):
    name: Optional[str] = None
    Umur: Optional[int] = None
    description: Optional[str] = None
    price: Optional[float] = None
# MODEL LOGIN
class LoginRequest(BaseModel):
    username: str
    password: str

OrderStatus = Literal["pending", "diproses", "selesai", "batal"]

class ProductOrderCreate(BaseModel):
    item_id: int = Field(gt=0)
    qty: int = Field(gt=0)

class ProductOrderUpdate(BaseModel):
    qty: Optional[int] = Field(default=None, gt=0)
    status: Optional[OrderStatus] = None

class ServiceOrderCreate(BaseModel):
    service_type: Literal["Fitting", "Appointment"]
    customer_name: str = Field(min_length=1, max_length=120)
    notes: Optional[str] = Field(default="", max_length=500)

class ServiceOrderUpdate(BaseModel):
    status: Optional[OrderStatus] = None
    notes: Optional[str] = Field(default=None, max_length=500)
#Jika ingin mendapatkan hashed password bcrypt dari password seperti agung123, Anda bisa menggunakan Python dengan library bcrypt.
#pip install bcrypt
# Contoh hash untuk password "agung123" (sudah tersimpan di users_db).

# SIMULASI DATABASE USER
users_db = {
    "admin": {
        "username": "admin",
        # Password: agung123
        #hashed password dihasilkan dari bcrypt hash
        "hashed_password": 
            "$2b$12$CIbJ.ODZfx3Q/iimd6jhaOZWTrlcRjfR2ZHGe2GaW1Jkksl2BhOXq",
        "role": "admin",
    }
}
# SIMULASI DATABASE ITEM

items_db = {
    1: {
        "name": "Kaos Putih OOTD Clean",
        "Umur": 0,
        "description": "Kaos putih clean fit, bahan premium adem buat OOTD sehari-hari",
        "price": 499000.0,
    },
    2: {
        "name": "Kaos Coklat Boxy Fit",
        "Umur": 0,
        "description": "Kaos coklat boxy fit oversize, nyaman dipakai santai",
        "price": 299000.0,
    },
    3: {
        "name": "Kaos Hitam Aesthetic Fit",
        "Umur": 0,
        "description": "Kaos hitam aesthetic street drip, bikin gaya makin kece",
        "price": 349000.0,
    },
    4: {
        "name": "Jaket Hitam Layering King",
        "Umur": 0,
        "description": "Jaket hitam outer pelapis, cocok buat layering malam",
        "price": 249000.0,
    },
}

product_orders_db = {}
service_orders_db = {}

def next_order_id(collection: dict) -> int:
    return max(collection.keys(), default=0) + 1

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

# VERIFY PASSWORD
def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    try:
        return pwd_context.verify(
            plain_password,
            hashed_password
        )
    except Exception:
        return False
    
# CREATE JWT TOKEN
def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None
):
    to_encode = data.copy()
    expire = (
        datetime.now(timezone.utc)
        +
        (
            expires_delta
            or timedelta(
                minutes=ACCESS_TOKEN_EXPIRE_MINUTES
            )
        )
    )
    to_encode.update({
        "exp": expire
    })
    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )
    return encoded_jwt
# GET CURRENT USER

# GET CURRENT USER
def get_current_user(
    credentials: HTTPAuthorizationCredentials =
        Depends(security)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token tidak valid atau telah kedaluwarsa.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")
        role = payload.get("role")

        if not username or not role:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    user = users_db.get(username)

    if user is None:
        raise credentials_exception

    return user
# ROOT
@app.get("/")
async def root():
    return {
        "message": "FastAPI CRUD API is running",
        "authentication": "JWT",
    }
# LOGIN
@app.post("/login")
async def login(
    request: LoginRequest
):
    user = users_db.get(
        request.username
    )
    # Username tidak ditemukan
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Username atau password salah",
        )
    # Cek password
    password_valid = verify_password(
        request.password,
        user["hashed_password"]
    )
    if not password_valid:
        raise HTTPException(
            status_code=401,
            detail="Username atau password salah",
        )
    # Generate JWT
    access_token = create_access_token({
        "sub":
            user["username"],
        "role":
            user["role"],
    })
    return {
        "access_token":
            access_token,
        "token_type":
            "bearer",
    }
# CEK USER LOGIN
@app.get("/me")
async def get_me(
    current_user: dict =
        Depends(get_current_user)

):
    return {
        "username":
            current_user["username"],
        "role":
            current_user["role"],
    }
# CREATE - POST
# WAJIB JWT SUDAH LOGIN
@app.post("/items/{item_id}")
async def create_item(
    item_id: int,
    item: Item,
    current_user: dict =
        Depends(get_current_user)
):
    if item_id in items_db:
        raise HTTPException(
            status_code=409,
            detail="Item already exists"
        )
    items_db[item_id] = item.model_dump()
    return {
        "message":
            f"Item created successfully by "
            f"{current_user['username']}",

        "item":
            items_db[item_id],
    }
# READ ALL - GET
# TIDAK WAJIB JWT
@app.get("/items")
async def read_items():
    return {
        "items": [
            {"item_id": item_id, **item}
            for item_id, item in items_db.items()
        ]
    }
# READ - GET
# TIDAK WAJIB JWT
@app.get("/items/{item_id}")
async def read_item(
    item_id: int
):
    if item_id not in items_db:
        raise HTTPException(
            status_code=404,
            detail="Item nggak Ada"
        )
    return {
        "item_id":
            item_id,
        "item":
            items_db[item_id],
    }
# UPDATE - PUT
# WAJIB JWT
@app.put("/items/{item_id}")
async def update_item(
    item_id: int,
    item: Item,
    current_user: dict =
        Depends(get_current_user)
):
    if item_id not in items_db:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )
    items_db[item_id] = item.model_dump()
    return {
        "message":
            f"Item updated successfully by "
            f"{current_user['username']}",
        "item":
            items_db[item_id],
    }
# DELETE
# WAJIB JWT
@app.delete("/items/{item_id}")
async def delete_item(
    item_id: int,
    current_user: dict =
        Depends(get_current_user)
):
    if item_id not in items_db:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )
    deleted_item = items_db.pop(
        item_id
    )
    return {
        "message":
            f"Item deleted successfully by "
            f"{current_user['username']}",

        "deleted_item":
            deleted_item,
    }

@app.post("/orders/products", status_code=status.HTTP_201_CREATED)
async def create_product_order(
    order: ProductOrderCreate,
    current_user: dict = Depends(get_current_user)
):
    if order.item_id not in items_db:
        raise HTTPException(
            status_code=404,
            detail="Produk tidak ditemukan"
        )
    order_id = next_order_id(product_orders_db)
    record = {
        "id": order_id,
        "item_id": order.item_id,
        "qty": order.qty,
        "price": float(items_db[order.item_id].get("price") or 0),
        "status": "pending",
        "created_at": now_iso(),
    }
    product_orders_db[order_id] = record
    return {
        "message": f"Order produk dibuat oleh {current_user['username']}",
        "order": record,
    }

@app.get("/orders/products")
async def read_product_orders(
    current_user: dict = Depends(get_current_user)
):
    return {
        "orders": [
            product_orders_db[key]
            for key in sorted(product_orders_db.keys())
        ]
    }

@app.get("/orders/products/{order_id}")
async def read_product_order(
    order_id: int,
    current_user: dict = Depends(get_current_user)
):
    if order_id not in product_orders_db:
        raise HTTPException(
            status_code=404,
            detail="Order produk tidak ditemukan"
        )
    return {"order": product_orders_db[order_id]}

@app.put("/orders/products/{order_id}")
async def update_product_order(
    order_id: int,
    order: ProductOrderUpdate,
    current_user: dict = Depends(get_current_user)
):
    if order_id not in product_orders_db:
        raise HTTPException(
            status_code=404,
            detail="Order produk tidak ditemukan"
        )
    record = product_orders_db[order_id]
    updates = order.model_dump(exclude_unset=True)
    if updates.get("qty") is not None:
        record["qty"] = updates["qty"]
    if updates.get("status") is not None:
        record["status"] = updates["status"]
    return {
        "message": f"Order produk diperbarui oleh {current_user['username']}",
        "order": record,
    }

@app.delete("/orders/products/{order_id}")
async def delete_product_order(
    order_id: int,
    current_user: dict = Depends(get_current_user)
):
    if order_id not in product_orders_db:
        raise HTTPException(
            status_code=404,
            detail="Order produk tidak ditemukan"
        )
    deleted_order = product_orders_db.pop(order_id)
    return {
        "message": f"Order produk dihapus oleh {current_user['username']}",
        "deleted_order": deleted_order,
    }

@app.post("/orders/services", status_code=status.HTTP_201_CREATED)
async def create_service_order(
    order: ServiceOrderCreate,
    current_user: dict = Depends(get_current_user)
):
    order_id = next_order_id(service_orders_db)
    record = {
        "id": order_id,
        "service_type": order.service_type,
        "customer_name": order.customer_name.strip(),
        "notes": (order.notes or "").strip(),
        "status": "pending",
        "created_at": now_iso(),
    }
    service_orders_db[order_id] = record
    return {
        "message": f"Order layanan dibuat oleh {current_user['username']}",
        "order": record,
    }

@app.get("/orders/services")
async def read_service_orders(
    current_user: dict = Depends(get_current_user)
):
    return {
        "orders": [
            service_orders_db[key]
            for key in sorted(service_orders_db.keys())
        ]
    }

@app.get("/orders/services/{order_id}")
async def read_service_order(
    order_id: int,
    current_user: dict = Depends(get_current_user)
):
    if order_id not in service_orders_db:
        raise HTTPException(
            status_code=404,
            detail="Order layanan tidak ditemukan"
        )
    return {"order": service_orders_db[order_id]}

@app.put("/orders/services/{order_id}")
async def update_service_order(
    order_id: int,
    order: ServiceOrderUpdate,
    current_user: dict = Depends(get_current_user)
):
    if order_id not in service_orders_db:
        raise HTTPException(
            status_code=404,
            detail="Order layanan tidak ditemukan"
        )
    record = service_orders_db[order_id]
    updates = order.model_dump(exclude_unset=True)
    if updates.get("status") is not None:
        record["status"] = updates["status"]
    if updates.get("notes") is not None:
        record["notes"] = updates["notes"].strip()
    return {
        "message": f"Order layanan diperbarui oleh {current_user['username']}",
        "order": record,
    }

@app.delete("/orders/services/{order_id}")
async def delete_service_order(
    order_id: int,
    current_user: dict = Depends(get_current_user)
):
    if order_id not in service_orders_db:
        raise HTTPException(
            status_code=404,
            detail="Order layanan tidak ditemukan"
        )
    deleted_order = service_orders_db.pop(order_id)
    return {
        "message": f"Order layanan dihapus oleh {current_user['username']}",
        "deleted_order": deleted_order,
    }

#pip install fastapi uvicorn python-jose[cryptography] passlib[bcrypt]