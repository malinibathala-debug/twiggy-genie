
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend import models
from backend.database import Base, engine

from backend.routes.auth import router as auth_router
from backend.routes.users import router as users_router
from backend.routes.restaurants import router as restaurants_router
from backend.routes.dishes import router as dishes_router
from backend.routes.cart import router as cart_router
from backend.routes.orders import router as orders_router
from backend.routes.eval import router as eval_router

from backend.mcp_server import mcp


# Create database tables
Base.metadata.create_all(bind=engine)


# Manage MCP server lifecycle
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with mcp.session_manager.run():
        yield


# Create FastAPI application
app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering assistant with MCP",
    version="1.0.0",
    lifespan=lifespan
)
# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(restaurants_router)
app.include_router(dishes_router)
app.include_router(cart_router)
app.include_router(orders_router)
app.include_router(eval_router)


# Mount MCP Streamable HTTP server
mcp.settings.streamable_http_path = "/"
app.mount("/mcp", mcp.streamable_http_app())


@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie!",
        "status": "running",
        "mcp_endpoint": "/mcp"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Twiggy Genie"
    }
