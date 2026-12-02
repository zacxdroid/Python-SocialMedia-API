from datetime import datetime
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Annotated

# U S E R S 
#Scheme for resquest
class UserCreate(BaseModel):
    email: EmailStr
    password: str

#Scheme for response
class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True

# P O S T S 

#Scheme for requests
class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True
    private: bool = False

class PostCreate(PostBase):
    pass # Accept whatever PostBase

#Schemas for our responses
class PostResponse(PostBase):
    id: int
    created_at: datetime
    owner_id: int
    owner: UserOut #return a class

    class Config:
        from_attributes = True

class PostVotes(BaseModel):
    Post: PostResponse
    votes: int


# A U T H
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None

# V O T E 
class Vote(BaseModel):
    post_id: int
    dir: Annotated[int, Field(ge=0, le=1)]