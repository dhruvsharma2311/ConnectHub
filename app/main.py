
from fastapi import FastAPI

from app.database.database import Base, engine
from app import models
from app.routers import users, posts


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="ConnectHub API",
    description="Social Blogging Platform Backend"
)


app.include_router(users.router)
app.include_router(posts.router)


@app.get("/")
def root():
    return {"message": "Welcome to ConnectHub API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
