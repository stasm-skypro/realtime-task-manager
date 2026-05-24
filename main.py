from fastapi import FastAPI

from app.api.endpoints.v1.tasks import router as tasks_router
from app.api.endpoints.v1.users import router as users_router

app = FastAPI()
app.include_router(tasks_router, prefix="/api/v1", tags=["tasks"])
app.include_router(users_router, prefix="/api/v1", tags=["users"])

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
