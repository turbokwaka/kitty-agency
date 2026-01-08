from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from app.database import engine, Base
from app.schemas import MessageResponse
from app.routers import spy_cats, missions, targets

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Spy Cat Agency API",
    description="Management application for the Spy Cat Agency to manage cats, missions, and targets",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(spy_cats.router)
app.include_router(missions.router)
app.include_router(targets.router)


@app.get(
    "/",
    tags=["Health"],
    response_model=MessageResponse,
    summary="Health check endpoint",
)
async def root():
    """Health check endpoint to verify the API is running"""
    return {
        "message": "Spy Cat Agency API is running",
        "detail": "Use /docs for API documentation",
    }


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"message": exc.detail},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
