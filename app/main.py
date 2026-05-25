#app.py

from fastapi import FastAPI
from app.routers.tasks import router
from app.routers.auth import router as authrouter
from app.db.database import Base,engine
from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind=engine)


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)
app.include_router(authrouter)

    
