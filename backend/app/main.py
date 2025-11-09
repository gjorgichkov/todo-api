from routes.users import router as user_router
from routes.todos import router as todo_router
from fastapi import FastAPI

app = FastAPI()

app.include_router(user_router)
app.include_router(todo_router)
