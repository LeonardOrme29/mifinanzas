from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import init_firebase
from app.routers import auth, categories, transactions, statistics, comparison, savings_goals, user_profile


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_firebase()
    yield


app = FastAPI(title="MIFINANZAS API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(transactions.router)
app.include_router(statistics.router)
app.include_router(comparison.router)
app.include_router(savings_goals.router)
app.include_router(user_profile.router)


@app.get("/")
def root():
    return {"message": "MIFINANZAS API running"}
