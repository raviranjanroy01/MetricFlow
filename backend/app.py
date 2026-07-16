from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from fastapi import Depends
from sqlalchemy.orm import Session

from database import engine
from database import get_db
from models import User
from models import Base

from schemas import UserLogin, UserCreate

from auth import hash_pasword, verify_password


app = FastAPI()

Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
def root():
    return{"message": "Backend running!"}

@app.get("/hello")
def hello():
    return{"message": "Hello from FastAPI"}

@app.post("/register")
def register_user(
    user:UserCreate,
    db:Session = Depends(get_db)
    
):
    
    
    new_user = User(
        email=user.email,
        password=hash_pasword(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)    


    return{
        "message": "User created",
        "id": new_user.id
    }

@app.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = (db.query(User).filter(User.email == user.email).first())
    if not db_user:
        return {"message": "User not found"}
    
    if not verify_password(user.password, db_user.password):
        return {"message": "wrong password"}
    
    return {"message": "Login successful"}