from fastapi import FastAPI
from database.db import engine
from auth.models import Base
from auth import login, profile, register
from ui import menu

app = FastAPI(title="Game Project")


Base.metadata.create_all(bind=engine)


app.include_router(register.router)
app.include_router(login.router)
app.include_router(profile.router)
app.include_router(menu.router)


@app.get("/")
def root():
    return {"message": "Game API is running"}
