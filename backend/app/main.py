from fastapi import FastAPI
from app.core.config import settings
from app.core.cors import add_cors
from app.routers.health import router as health_router
from app.routers.auth import router as auth_router
from app.routers.me import router as me_router
from app.routers.documents import router as documents_router
from app.routers.search import router as search_router
from app.routers.rag import router as rag_router
from app.routers.agent import router as agent_router

app = FastAPI(title=settings.APP_NAME)
add_cors(app)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(me_router)
app.include_router(documents_router)
app.include_router(search_router)
app.include_router(rag_router)
app.include_router(agent_router)
