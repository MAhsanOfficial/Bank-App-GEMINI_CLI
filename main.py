from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Dict, Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone

# --- Configuration ---
SECRET_KEY = "your-secret-key"  # Replace with a strong, secret key
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# --- Password Hashing ---
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- In-memory User Database ---
# In a real application, you'd use a proper database.
# For this example, we'll store hashed PINs.
users_db = {
    "Alice": {
        "name": "Alice",
        "hashed_pin": pwd_context.hash("1234"),
        "bank_balance": 1000,
    },
    "Bob": {
        "name": "Bob",
        "hashed_pin": pwd_context.hash("5678"),
        "bank_balance": 500,
    },
}

# --- FastAPI App ---
app = FastAPI()

# --- CORS Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Models ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class DepositRequest(BaseModel):
    amount: float

class BankTransferRequest(BaseModel):
    receiver_name: str
    amount: float

# --- Authentication ---
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def verify_pin(plain_pin, hashed_pin):
    return pwd_context.verify(plain_pin, hashed_pin)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    user = users_db.get(token_data.username)
    if user is None:
        raise credentials_exception
    return user

# --- Endpoints ---
@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = users_db.get(form_data.username)
    if not user or not verify_pin(form_data.password, user["hashed_pin"]):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or PIN",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["name"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/")
async def read_root():
    return {"message": "Bank API running"}

@app.get("/users/me")
async def read_users_me(current_user: dict = Depends(get_current_user)):
    return current_user
    
@app.post("/deposit")
async def deposit_funds(deposit_req: DepositRequest, current_user: dict = Depends(get_current_user)):
    if deposit_req.amount <= 0:
        raise HTTPException(status_code=400, detail="Deposit amount must be positive")
    
    current_user["bank_balance"] += deposit_req.amount
    return {"message": "Deposit successful", "current_balance": current_user["bank_balance"]}

@app.post("/bank-transfer")
async def bank_transfer(transfer_req: BankTransferRequest, current_user: dict = Depends(get_current_user)):
    receiver = users_db.get(transfer_req.receiver_name)

    if not receiver:
        raise HTTPException(status_code=404, detail="Receiver not found")
    if transfer_req.amount <= 0:
        raise HTTPException(status_code=400, detail="Transfer amount must be positive")
    if current_user["bank_balance"] < transfer_req.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")
    
    current_user["bank_balance"] -= transfer_req.amount
    receiver["bank_balance"] += transfer_req.amount
    
    return {
        "message": "Transfer successful",
        "sender_new_balance": current_user["bank_balance"],
    }