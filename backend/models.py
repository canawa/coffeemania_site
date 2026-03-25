from pydantic import BaseModel

class User(BaseModel):
    email: str
    password: str
    created_at: str