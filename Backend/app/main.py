from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import auth, profile, match, chat, meeting, meeting_execution, family, muhurat, wedding, subscription, admin, notification, security, vendor
from app.database import engine, Base
from app.models import user, profile as profile_models, discovery as discovery_models, chat as chat_models

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="BE Shadi API",
    description="Complete Matrimonial Platform API",
    version="1.0.0",
    debug=True
)

# Add CORS middleware - Allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for web, mobile apps, etc.
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods including OPTIONS
    allow_headers=["*"],  # Allow all headers including Content-Type
    expose_headers=["*"]
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(profile.router, prefix="/api/v1/profiles", tags=["Profiles"])
app.include_router(match.router, prefix="/api/v1", tags=["Matches"])
app.include_router(chat.router, prefix="/api/v1", tags=["Chats"])
app.include_router(meeting.router, prefix="/api/v1", tags=["Meetings"])
app.include_router(meeting_execution.router, prefix="/api/v1", tags=["Meeting Execution"])
app.include_router(family.router, prefix="/api/v1", tags=["Family"])
app.include_router(muhurat.router, prefix="/api/v1", tags=["Muhurat Selection"])
app.include_router(wedding.router, prefix="/api/v1", tags=["Wedding Services"])
app.include_router(subscription.router, prefix="/api/v1", tags=["Subscription & Payment"])
app.include_router(admin.router, prefix="/api/v1", tags=["Admin Dashboard"])
app.include_router(notification.router, prefix="/api/v1", tags=["Notifications"])
app.include_router(security.router, prefix="/api/v1", tags=["Security"])
app.include_router(vendor.router, prefix="/api/v1/vendor", tags=["Vendor"])

@app.get("/")
async def root():
    return {"message": "Welcome to BE Shadi API"}