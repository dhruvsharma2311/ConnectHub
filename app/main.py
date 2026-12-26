
from fastapi import FastAPI

from app.database.database import Base, engine
from app import models
from app.core import cloudinary_config  # runs the Cloudinary setup
from app.routers import users, posts, auth, images


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="ConnectHub API",
    description="Social Blogging Platform Backend"
)


app.include_router(users.router)
app.include_router(posts.router)
app.include_router(auth.router)
app.include_router(images.router)


@app.get("/")
def root():
    return {"message": "Welcome to ConnectHub API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
