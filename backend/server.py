from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from db_utils import DatabaseManager
from datetime import datetime, timezone
import google.generativeai as genai

# --------------------
# Load environment
# --------------------
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection (optional)
mongo_url = os.environ.get('MONGO_URL')
if mongo_url:
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ.get('DB_NAME', 'text2sql_db')]

# --------------------
# FastAPI App setup
# --------------------
app = FastAPI(title="Text2SQL API", version="1.0.0")
api_router = APIRouter(prefix="/api")

# --------------------
# Global DB manager
# --------------------
db_manager = DatabaseManager()

# --------------------
# Gemini setup
# --------------------
gemini_key = os.getenv("GEMINI_API_KEY")
if not gemini_key:
    raise ValueError("Missing GEMINI_API_KEY in .env file")

genai.configure(api_key=gemini_key)

# ✅ use this stable model instead of gemini-1.5-flash
model = genai.GenerativeModel("gemini-1.5-pro")

# --------------------
# Pydantic Models
# --------------------
class ConnectRequest(BaseModel):
    db_uri: str
    db_type: Optional[str] = "sqlite"

class ConnectResponse(BaseModel):
    success: bool
    message: str
    schema: Optional[Dict[str, List[Dict[str, str]]]] = None

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    success: bool
    message: str
    sql_query: Optional[str] = None
    data: Optional[List[Dict[str, Any]]] = None
    columns: Optional[List[str]] = None


# --------------------
# API ROUTES
# --------------------
@api_router.get("/")
async def root():
    return {"message": "Text2SQL API is running"}


@api_router.post("/connect", response_model=ConnectResponse)
async def connect_database(request: ConnectRequest):
    """Connect to database and extract schema"""
    try:
        result = db_manager.connect(request.db_uri)
        return ConnectResponse(**result)
    except Exception as e:
        logging.error(f"Connection error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.post("/query", response_model=QueryResponse)
async def execute_query(request: QueryRequest):
    """Generate SQL from natural language and execute it"""
    try:
        if not db_manager.engine:
            return QueryResponse(success=False, message="Connect to a database first")

        schema_text = db_manager.get_schema_text()

        system_message = (
            "You are an expert SQL generator. "  
            "Convert the user's question into a valid SQL query using the provided schema. "
            "Rules: 1) Only SELECT queries, never modify data. "
            "2) Use only tables/columns present in schema. "
            "3) Return only the SQL query (no explanation or markdown)."
        )

        user_prompt = f"Schema:\n{schema_text}\n\nQuestion:\n{request.question}\n\nSQL:"

        # Use Gemini model
        full_prompt = f"{system_message}\n\n{user_prompt}"
        response = model.generate_content(full_prompt)

        sql_query = response.text.strip()

        # Remove markdown fences if any
        if sql_query.startswith("```"):
            sql_query = sql_query.replace("```sql", "").replace("```", "").strip()

        # Execute query
        result = db_manager.execute_query(sql_query)

        return QueryResponse(
            success=result["success"],
            message=result["message"],
            sql_query=sql_query,
            data=result.get("data"),
            columns=result.get("columns"),
        )

    except Exception as e:
        logging.error(f"Query generation error: {str(e)}")
        return QueryResponse(success=False, message=str(e))


@api_router.post("/disconnect")
async def disconnect_database():
    db_manager.disconnect()
    return {"success": True, "message": "Disconnected successfully"}


# --------------------
# Middleware
# --------------------
app.include_router(api_router)
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),  # Allow frontend
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------
# Logging
# --------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@app.on_event("shutdown")
async def shutdown_db_client():
    if mongo_url:
        client.close()
    db_manager.disconnect()
