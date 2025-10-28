from fastapi import FastAPI

from auth.router import users_router


app = FastAPI()
app.include_router(users_router, prefix="/users")  # <- attach router here


@app.get("/")
async def root():
    return {"message": "Hello World"}
