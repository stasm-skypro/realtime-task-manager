from fastapi import FastAPI

from app.db.database import engine
from app.tasks.api.v2.tasks import router as tasks_router
from app.users.api.v2.users import router as users_router
from app.users.models.users import Base

app = FastAPI()
app.include_router(tasks_router, prefix="/api/v2", tags=["tasks"])
app.include_router(users_router, prefix="/api/v2", tags=["users"])

Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
