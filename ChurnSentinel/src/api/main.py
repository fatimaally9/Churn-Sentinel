import time
import logging
from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from jose import jwt

from src.api.auth import SECRET_KEY, ALGORITHM, get_current_user
from src.api.routes import predict, segment, campaign

logger = logging.getLogger("api")
logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="ChurnSentry API", 
    version="1.0.0",
    description="Production-grade API for customer churn prediction and retention recommendations."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Request/response logging middleware."""
    start_time = time.time()
    logger.info(f"Incoming request: {request.method} {request.url}")
    
    response = await call_next(request)
    
    process_time = time.time() - start_time
    logger.info(f"Response status: {response.status_code} completed in {process_time:.4f}s")
    
    return response

@app.post("/auth/token", summary="Login endpoint to get JWT token")
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """Mock login endpoint returning a 24-hour expiration token."""
    # In a real system, you would verify against database
    if form_data.username and form_data.password:
        access_token_expires = timedelta(hours=24)
        expire = datetime.utcnow() + access_token_expires
        to_encode = {"sub": form_data.username, "exp": expire}
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return {"access_token": encoded_jwt, "token_type": "bearer"}
    else:
        raise HTTPException(status_code=400, detail="Incorrect username or password")

# Include routers, protecting them with exactly the specified dependency
app.include_router(predict.router, prefix="/api/v1", dependencies=[Depends(get_current_user)])
app.include_router(segment.router, prefix="/api/v1", dependencies=[Depends(get_current_user)])
app.include_router(campaign.router, prefix="/api/v1", dependencies=[Depends(get_current_user)])

@app.get("/health", tags=["Health"])
def health_check():
    """System health check."""
    return {"status": "healthy"}
