"""NOVA Brain FastAPI application (local desktop API)."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.local_origin_guard import LocalOriginGuard
from backend.api.routes.accounts import router as accounts_router
from backend.api.routes.connected_profiles import router as connected_profiles_router
from backend.api.routes.account_connections import router as account_connections_router
from backend.api.routes.communication_briefing import router as communication_briefing_router
from backend.api.routes.mail_upload import router as mail_upload_router
from backend.api.routes.actions import router as actions_router
from backend.api.routes.analysis_settings import router as analysis_settings_router
from backend.api.routes.budget import router as budget_router
from backend.api.routes.brain import router as brain_router
from backend.api.routes.briefing import router as briefing_router
from backend.api.routes.commissions import router as commissions_router
from backend.api.routes.diagnostics import router as diagnostics_router
from backend.api.routes.documents import router as documents_router
from backend.api.routes.document_tree import router as document_tree_router
from backend.api.routes.import_routes import router as import_router
from backend.api.routes.knowledge import router as knowledge_router
from backend.api.routes.offers import router as offers_router
from backend.api.routes.open import router as open_router
from backend.api.routes.orders import router as orders_router
from backend.api.routes.sales import router as sales_router
from backend.api.routes.suppliers import router as suppliers_router
from backend.api.routes.supplier_links import router as supplier_links_router
from backend.api.routes.translate import router as translate_router
from backend.api.routes.watch import router as watch_router
from backend.api.routes.workspace import router as workspace_router
from backend.core.brain.decision_engine import DecisionEngine
from backend.core.memory.business_memory import BusinessMemory

app = FastAPI(title="NOVA Brain", version="2.28.0", description="Directeur commercial IA : documents -> connaissances -> intelligence commerciale -> actions.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://<scrubbed-url-domain>", "http://<scrubbed-url-domain>",
        "http://<scrubbed-url-domain>", "http://<scrubbed-url-domain>",
        "tauri://localhost", "http://<scrubbed-url-domain>", "https://<scrubbed-url-domain>",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Enforced for browser requests, including simple cross-site GET/POST requests.
# Does not replace authorization against malicious local processes.
app.add_middleware(LocalOriginGuard)

for router in (
    accounts_router, connected_profiles_router, account_connections_router, communication_briefing_router, mail_upload_router, actions_router, analysis_settings_router, budget_router, brain_router, briefing_router,
    commissions_router, diagnostics_router, documents_router, document_tree_router, import_router,
    knowledge_router, offers_router, open_router, orders_router, sales_router,
    suppliers_router, supplier_links_router, translate_router, watch_router, workspace_router,
):
    app.include_router(router)

memory = BusinessMemory()
decision_engine = DecisionEngine()

@app.get("/")
def root():
    return {"application": "NOVA Brain", "status": "online", "version": "2.28.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/memory")
def memory_summary():
    from backend.core.memory.memory_cache import MemoryCache
    return MemoryCache.memory().get_summary()
