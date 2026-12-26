from fastapi import FastAPI

from .routes.api import router

app = FastAPI(title="Customer Email Assistant")
app.include_router(router)
