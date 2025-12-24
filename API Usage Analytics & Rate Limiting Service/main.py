from fastapi import FastAPI, Request, HTTPException, Depends
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime

app = FastAPI()

DATABASE_URL = "sqlite:///./usage.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class APIUsage(Base):
    __tablename__ = "api_usage"
    id = Column(Integer, primary_key=True)
    client_id = Column(String, index=True)
    endpoint = Column(String)
    count = Column(Integer, default=0)
    last_access = Column(String)

Base.metadata.create_all(bind=engine)

RATE_LIMIT = 5  # requests per client per endpoint

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    # Skip rate limiting for docs & root
    if request.url.path in ["/", "/docs", "/openapi.json", "/favicon.ico"]:
        return await call_next(request)

    client_id = request.headers.get("X-Client-ID")
    if not client_id:
        raise HTTPException(status_code=400, detail="X-Client-ID header required")

    db = SessionLocal()
    endpoint = request.url.path

    usage = db.query(APIUsage).filter_by(
        client_id=client_id,
        endpoint=endpoint
    ).first()

    if not usage:
        usage = APIUsage(
            client_id=client_id,
            endpoint=endpoint,
            count=1,
            last_access=str(datetime.utcnow())
        )
        db.add(usage)
    else:
        if usage.count >= RATE_LIMIT:
            db.close()
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        usage.count += 1
        usage.last_access = str(datetime.utcnow())

    db.commit()
    db.close()

    response = await call_next(request)
    return response


@app.get("/data")
def protected_data():
    return {"message": "You are accessing protected data"}

@app.get("/usage/{client_id}")
def get_usage(client_id: str):
    db = SessionLocal()
    usage = db.query(APIUsage).filter_by(client_id=client_id).all()
    db.close()
    return usage

@app.get("/")
def root():
    return {
        "message": "API Usage Analytics & Rate Limiting Service is running"
    }