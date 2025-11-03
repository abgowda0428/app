from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime, timezone
from db_utils import DatabaseManager
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Global database manager
db_manager = DatabaseManager()

# Define Models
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

# Add your routes to the router instead of directly to app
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
        # Check if database is connected
        if not db_manager.engine:
            return QueryResponse(
                success=False,
                message="Please connect to a database first",
                sql_query=None,
                data=None
            )
        
        # Get schema text
        schema_text = db_manager.get_schema_text()
        
        # Create system message for SQL generation
        system_message = """You are an expert SQL generator.
Convert the user's question into a valid SQL query using only the given schema.
Follow these rules:
1. Never modify data (only SELECT).
2. Use only tables and columns mentioned in the schema.
3. Generate syntactically correct SQL.
4. Return only SQL without explanation or markdown formatting."""
        
        # Initialize LLM chat
        llm_chat = LlmChat(
            api_key=os.environ.get('EMERGENT_LLM_KEY'),
            session_id=f"text2sql-{uuid.uuid4()}",
            system_message=system_message
        ).with_model("openai", "gpt-5")
        
        # Create user message with schema and question
        user_prompt = f"""Schema:
{schema_text}

Question:
{request.question}

Generate only the SQL query without any explanation."""
        
        user_message = UserMessage(text=user_prompt)
        
        # Get SQL query from LLM
        sql_response = await llm_chat.send_message(user_message)
        sql_query = sql_response.strip()
        
        # Clean up SQL query (remove markdown code blocks if present)
        if sql_query.startswith("```sql"):
            sql_query = sql_query.replace("```sql", "").replace("```", "").strip()
        elif sql_query.startswith("```"):
            sql_query = sql_query.replace("```", "").strip()
        
        # Execute the query
        result = db_manager.execute_query(sql_query)
        
        return QueryResponse(
            success=result["success"],
            message=result["message"],
            sql_query=sql_query,
            data=result.get("data"),
            columns=result.get("columns")
        )
        
    except Exception as e:
        logging.error(f"Query generation error: {str(e)}")
        return QueryResponse(
            success=False,
            message=f"Error: {str(e)}",
            sql_query=None,
            data=None
        )

@api_router.post("/disconnect")
async def disconnect_database():
    """Disconnect from current database"""
    db_manager.disconnect()
    return {"success": True, "message": "Disconnected successfully"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
    db_manager.disconnect()