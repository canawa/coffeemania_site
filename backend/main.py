import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import uuid4
from fastapi.middleware.cors import CORSMiddleware
import sqlite3 as sq
from database import create_tables
from models import User
import jwt
from datetime import datetime, timedelta
import time
create_tables()
load_dotenv()

private_key = os.getenv("NEXT_API_SECRET")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def create_jwt(email: str, role: str, keys: dict):
    header = {
        "alg": "HS256",
        "typ": "JWT"
    }
    payload = {
        'email': email,
        'role': role,
        'keys': keys,
        'exp': datetime.now() + timedelta(minutes=30),
    }
    token = jwt.encode(payload, private_key, algorithm="HS256", headers=header)
    return token

@app.get("/")
def read_root():
    return {"message": "Hello, World!"}

@app.get("/login")
def login(email: str, password: str, remember: bool):
    return {"message": email, "password": password, "remember": remember}

@app.post("/register")
def register(user: User):
    with sq.connect("database.db") as con:
        cursor = con.cursor()
        cursor.execute("SELECT 1 FROM users WHERE email = ? LIMIT 1", (user.email,))
        existing_user = cursor.fetchone()

        if existing_user:
            return {"status": 'error', "message": "Этот email уже занят"}

        cursor.execute("INSERT INTO users (email, password, created_at) VALUES (?, ?, ?)", (user.email, user.password, user.created_at))
        con.commit()
    return {"status": 'success'}