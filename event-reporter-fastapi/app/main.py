from fastapi import FastAPI
from .database import engine, Base
from .routers import admin, events, reports

def create_app():
    Base.metadata.create_all(bind=engine)
    app = FastAPI(title="Campus Event Reporting Prototype")
    app.include_router(admin.router)
    app.include_router(events.router)
    app.include_router(reports.router)
    return app

app = create_app()
