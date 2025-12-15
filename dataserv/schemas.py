from pydantic import BaseModel

class RegReq(BaseModel):
    username: str
    password: str

class RegResp(BaseModel):
    id: int
    username: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class LoginReq(BaseModel):
    username: str
    password: str

class MeResp(BaseModel):
    id: int
    username: str
    role: str
