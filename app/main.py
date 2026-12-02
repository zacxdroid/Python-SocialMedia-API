# FastAPI is a web framework for building APIs
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# Creating our Models, connection, everything
from . import models
from .database import engine
# Routers
from .routers import post, user, auth, vote

models.Base.metadata.create_all(bind=engine) #This will create our tables within Postgres

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], #Every single domain can access our API, this is not good for production, but for development it is fine
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(vote.router)