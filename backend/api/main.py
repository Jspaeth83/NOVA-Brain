from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes.brain import (
    router as brain_router,
)

from backend.api.routes.import_routes import (
    router as import_router,
)

from backend.api.routes.offers import (
    router as offers_router,
)

from backend.api.routes.suppliers import (
    router as suppliers_router,
)

from backend.api.routes.knowledge import (
    router as knowledge_router,
)

from backend.core.memory.business_memory import (
    BusinessMemory,
)

from backend.core.brain.decision_engine import (
    DecisionEngine,
)

app = FastAPI(
    title="NOVA Brain",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
        "http://localhost:5176",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5175",
        "http://127.0.0.1:5176",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    brain_router
)

app.include_router(
    import_router
)

app.include_router(
    offers_router
)

app.include_router(
    suppliers_router
)

app.include_router(
    knowledge_router
)

memory = BusinessMemory()

decision_engine = (
    DecisionEngine()
)


@app.get("/")
def root():

    return {
        "application": "NOVA Brain",
        "status": "online",
        "version": "0.1.0",
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
    }


@app.get("/memory")
def memory_summary():

    return memory.get_summary()


@app.get("/recommendations")
def recommendations():

    sample_data = [
        {
            "type": "client",
            "priority": 10,
            "title": "Client inactif",
            "reason": (
                "Aucune commande "
                "depuis 90 jours"
            ),
            "action": (
                "Appeler aujourd'hui"
            ),
            "potential": 5000,
        },
        {
            "type": "supplier",
            "priority": 7,
            "title": (
                "Fournisseur en croissance"
            ),
            "reason": (
                "Hausse des ventes"
            ),
            "action": (
                "Prévoir une visite"
            ),
            "potential": 2500,
        },
    ]

    results = (
        decision_engine.analyze(
            sample_data
        )
    )

    return [
        {
            "type": item.type,
            "priority": item.priority,
            "title": item.title,
            "reason": item.reason,
            "action": item.action,
            "potential": item.potential,
        }
        for item in results
    ]