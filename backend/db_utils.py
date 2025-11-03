from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import SQLAlchemyError
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.engine = None
        self.db_uri = None
        self.schema_info = None
    
    def connect(self, db_uri: str) -> Dict[str, Any]:
        """Connect to database and extract schema"""
        try:
            # Create engine
            self.engine = create_engine(db_uri)
            self.db_uri = db_uri
            
            # Test connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            
            # Extract schema
            self.schema_info = self._extract_schema()
            
            return {
                "success": True,
                "message": "Connected successfully",
                "schema": self.schema_info
            }
        except SQLAlchemyError as e:
            logger.error(f"Database connection error: {str(e)}")
            return {
                "success": False,
                "message": f"Connection failed: {str(e)}",
                "schema": None
            }
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return {
                "success": False,
                "message": f"Unexpected error: {str(e)}",
                "schema": None
            }
    
    def _extract_schema(self) -> Dict[str, List[Dict[str, str]]]:
        """Extract table and column information"""
        if not self.engine:
            return {}
        
        inspector = inspect(self.engine)
        schema = {}
        
        for table_name in inspector.get_table_names():
            columns = []
            for column in inspector.get_columns(table_name):
                columns.append({
                    "name": column["name"],
                    "type": str(column["type"])
                })
            schema[table_name] = columns
        
        return schema
    
    def get_schema_text(self) -> str:
        """Convert schema to text format for LLM"""
        if not self.schema_info:
            return "No schema available"
        
        schema_text = ""
        for table_name, columns in self.schema_info.items():
            schema_text += f"\nTable: {table_name}\n"
            for col in columns:
                schema_text += f"  - {col['name']} ({col['type']})\n"
        
        return schema_text
    
    def execute_query(self, sql_query: str) -> Dict[str, Any]:
        """Execute SQL query and return results"""
        if not self.engine:
            return {
                "success": False,
                "message": "No database connection",
                "data": []
            }
        
        # Security: Only allow SELECT queries
        query_upper = sql_query.strip().upper()
        if not query_upper.startswith("SELECT"):
            return {
                "success": False,
                "message": "Only SELECT queries are allowed",
                "data": []
            }
        
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(sql_query))
                
                # Convert results to list of dicts
                columns = result.keys()
                rows = [dict(zip(columns, row)) for row in result.fetchall()]
                
                return {
                    "success": True,
                    "message": "Query executed successfully",
                    "data": rows,
                    "columns": list(columns)
                }
        except SQLAlchemyError as e:
            logger.error(f"Query execution error: {str(e)}")
            return {
                "success": False,
                "message": f"Query failed: {str(e)}",
                "data": []
            }
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return {
                "success": False,
                "message": f"Unexpected error: {str(e)}",
                "data": []
            }
    
    def disconnect(self):
        """Close database connection"""
        if self.engine:
            self.engine.dispose()
            self.engine = None
            self.db_uri = None
            self.schema_info = None