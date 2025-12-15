from pydantic import BaseModel, field_validator

class RegReq(BaseModel):
    username: str
    password: str
    
    @field_validator('username')
    @classmethod
    def validate_username(cls, v):
        if not v or not v.strip():
            raise ValueError('Имя не может быть пустым')
        if len(v) < 3:
            raise ValueError('Имя должно быть хотя бы из 3 символов')
        return v
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if not v or len(v) < 3:
            raise ValueError('Пароль должен быть хотя бы из 3 символов')
        return v

class RegResp(BaseModel):
    id: int
    username: str

class Token(BaseModel):
    token: str
    uid: int

class LoginReq(BaseModel):
    username: str
    password: str

class MeResp(BaseModel):
    id: int
    username: str
    role: str

class GenreUpdate(BaseModel):
    genres: list[int]
