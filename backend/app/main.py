from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import matches, users, tournaments, export

# Crear tablas (en desarrollo, usar Alembic para producción)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Truco Anotador API",
    description="API para anotar partidas de Truco Argentino con gestión de torneos",
    version="1.0.0"
)

# CORS para el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(users.router)
app.include_router(matches.router)
app.include_router(tournaments.router)
app.include_router(export.router)


@app.get("/")
def root():
    return {
        "message": "Truco Anotador API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}