from fastapi import FastAPI

app = FastAPI()
app.include_router(..., prefix="/api/v1", tags=["tasks"])
app.include_router(..., prefix="/api/v1", tags=["users"])

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
