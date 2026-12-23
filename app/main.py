from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import routes

app = FastAPI(
    title="Gestão de Formação — Município de Vila Verde",
    description="API para gestão do ciclo de formação profissional dos trabalhadores municipais.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes.router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "aplicacao": "Gestão de Formação — Município de Vila Verde",
        "docs": "/docs",
        "versao": "1.0.0",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
