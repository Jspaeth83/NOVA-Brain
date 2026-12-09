"""
NOVA Brain : l'application FastAPI.

L'application FastAPI est declaree dans ce module sous le nom
"app". C'est ce module qu'uvicorn charge :

    python -m uvicorn backend.api.main:app
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes.accounts import (
    router as accounts_router,
)

from backend.api.routes.actions import (
    router as actions_router,
)

from backend.api.routes.brain import (
    router as brain_router,
)

from backend.api.routes.briefing import (
    router as briefing_router,
)

from backend.api.routes.commissions import (
    router as commissions_router,
)

from backend.api.routes.diagnostics import (
    router as diagnostics_router,
)

from backend.api.routes.import_routes import (
    router as import_router,
)

from backend.api.routes.knowledge import (
    router as knowledge_router,
)

from backend.api.routes.offers import (
    router as offers_router,
)

from backend.api.routes.open import (
    router as open_router,
)

from backend.api.routes.orders import (
    router as orders_router,
)

from backend.api.routes.sales import (
    router as sales_router,
)

from backend.api.routes.suppliers import (
    router as suppliers_router,
)

from backend.api.routes.tarifs import (
    router as tarifs_router,
)

from backend.api.routes.translate import (
    router as translate_router,
)

from backend.api.routes.watch import (
    router as watch_router,
)

from backend.api.routes.workspace import (
    router as workspace_router,
)

from backend.core.brain.decision_engine import (
    DecisionEngine,
)

from backend.core.memory.business_memory import (
    BusinessMemory,
)

app = FastAPI(
    title="NOVA Brain",
    version="2.28.0",
    description=(
        "Directeur commercial IA : documents -> "
        "connaissances -> relations metier -> "
        "intelligence commerciale -> opportunites "
        "-> actions."
    ),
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
        "tauri://localhost",
        "http://tauri.localhost",
        "https://tauri.localhost",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in (
    accounts_router,
    actions_router,
    brain_router,
    briefing_router,
    commissions_router,
    diagnostics_router,
    import_router,
    knowledge_router,
    offers_router,
    open_router,
    orders_router,
    sales_router,
    suppliers_router,
    tarifs_router,
    translate_router,
    watch_router,
    workspace_router,
):

    app.include_router(router)

memory = BusinessMemory()

decision_engine = DecisionEngine()


@app.get("/")
def root():

    return {
        "application": "NOVA Brain",
        "status": "online",
        "version": "2.28.0",
    }


@app.get("/health")
def health_check():

    return {"status": "healthy"}


@app.get("/memory")
def memory_summary():

    from backend.core.memory.memory_cache import (
        MemoryCache,
    )

    return MemoryCache.memory().get_summary()
