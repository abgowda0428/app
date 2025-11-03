# Text2SQL Application

A production-ready application that converts natural language questions into SQL queries and executes them on any connected database using OpenAI GPT-5.

## 🚀 Features

- **Dynamic Database Connection**: Connect to SQLite, MySQL, or PostgreSQL databases
- **Automatic Schema Extraction**: Automatically detects and displays all tables and columns
- **Natural Language to SQL**: Uses GPT-5 to convert plain English questions into valid SQL
- **Real-time Query Execution**: Executes generated SQL and displays results instantly
- **Read-Only Safety**: Only SELECT queries are allowed for data safety
- **Beautiful UI**: Modern React interface with schema visualization and result tables
- **Sample Database**: Includes a pre-populated SQLite database for testing

## 📋 Prerequisites

- Python 3.11+
- Node.js 18+
- yarn package manager

## 🛠️ Installation

### Backend Setup

```bash
cd /app/backend

# Install Python dependencies
pip install -r requirements.txt

# The EMERGENT_LLM_KEY is already configured in .env
```

### Frontend Setup

```bash
cd /app/frontend

# Install Node dependencies
yarn install
```

## 🎮 Running the Application

### Start Backend (FastAPI)

```bash
# Backend runs on port 8001
sudo supervisorctl restart backend
```

### Start Frontend (React)

```bash
# Frontend runs on port 3000
sudo supervisorctl restart frontend
```

The application will be available at your deployed URL.

## 📝 Usage Guide

### 1. Connect to Database

**Using the Sample Database:**
- Database Type: SQLite
- Connection URI: `sqlite:////app/backend/sample_company.db`
- Click "Connect"

**Using Your Own Database:**

**SQLite:**
```
sqlite:////absolute/path/to/your/database.db
```

**MySQL:**
```
mysql://username:password@localhost:3306/database_name
```

**PostgreSQL:**
```
postgresql://username:password@localhost:5432/database_name
```

### 2. View Database Schema

Once connected, you'll see all tables and their columns with data types displayed in organized cards.

### 3. Ask Questions

Enter your question in natural language. Examples:
- "Show all employees in the Engineering department"
- "What is the average salary by department?"
- "List all projects with budget greater than $100,000"
- "Who are the top 3 highest paid employees?"

Or click on the sample question buttons for quick testing.

### 4. View Results

- **Generated SQL**: The AI-generated SQL query is displayed in a syntax-highlighted box
- **Query Results**: Data is shown in a clean, formatted table
- **Row Count**: Number of rows returned is displayed

## 🗄️ Sample Database Schema

The included `sample_company.db` contains:

### departments
- id (INTEGER)
- name (TEXT)
- location (TEXT)

### employees
- id (INTEGER)
- name (TEXT)
- email (TEXT)
- department_id (INTEGER)
- salary (REAL)
- hire_date (TEXT)

### projects
- id (INTEGER)
- name (TEXT)
- department_id (INTEGER)
- budget (REAL)
- status (TEXT)

## 🔒 Security Features

1. **Read-Only Queries**: Backend enforces SELECT-only queries
2. **LLM Safety Layer**: GPT-5 intelligently converts dangerous queries to safe SELECT statements
3. **SQL Injection Protection**: Uses SQLAlchemy with parameterized queries
4. **Input Validation**: All inputs are validated before processing

## 🏗️ Architecture

```
text2sql-app/
├── backend/
│   ├── server.py              # FastAPI application
│   ├── db_utils.py            # Database connection & schema extraction
│   ├── create_sample_db.py   # Sample database generator
│   ├── sample_company.db     # Sample SQLite database
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # Environment variables
├── frontend/
│   └── src/
│       ├── App.js             # Main React component
│       ├── pages/
│       │   └── Text2SQL.jsx   # Main application page
│       └── components/ui/     # Shadcn UI components
└── README.md
```

## 🔧 API Endpoints

### POST /api/connect
Connects to a database and extracts schema.

**Request:**
```json
{
  "db_uri": "sqlite:////path/to/db.db",
  "db_type": "sqlite"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Connected successfully",
  "schema": {
    "table_name": [
      {"name": "column_name", "type": "column_type"}
    ]
  }
}
```

### POST /api/query
Generates SQL from natural language and executes it.

**Request:**
```json
{
  "question": "Show all employees with salary greater than 100000"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Query executed successfully",
  "sql_query": "SELECT * FROM employees WHERE salary > 100000",
  "data": [...],
  "columns": ["id", "name", "email", ...]
}
```

### POST /api/disconnect
Disconnects from the current database.

## 🎨 Technology Stack

- **Frontend**: React 19, Tailwind CSS, Shadcn UI, Axios
- **Backend**: FastAPI, Python 3.11
- **Database**: SQLAlchemy (supports SQLite, MySQL, PostgreSQL)
- **AI**: OpenAI GPT-5 via Emergent LLM Integration
- **Deployment**: Kubernetes with Supervisor

## 🚧 Troubleshooting

### Backend not starting?
```bash
# Check backend logs
tail -n 50 /var/log/supervisor/backend.*.log

# Restart backend
sudo supervisorctl restart backend
```

### Frontend not loading?
```bash
# Check if backend is running
curl https://your-url.com/api/

# Restart frontend
sudo supervisorctl restart frontend
```

### Database connection failed?
- Verify the connection URI format is correct
- Check that the database file exists (for SQLite)
- Ensure database credentials are correct (for MySQL/PostgreSQL)
- Check firewall settings for remote databases

## 📊 Sample Queries to Try

1. **Simple Query**: "List all departments"
2. **Filtering**: "Show employees with salary above 100000"
3. **Aggregation**: "What is the average salary by department?"
4. **Joins**: "Show all employees with their department names"
5. **Ordering**: "Who are the top 5 highest paid employees?"
6. **Counting**: "How many projects are in progress?"
7. **Complex**: "Find departments with more than 2 employees"

## 🌟 Features Highlights

- ✅ Supports multiple database types (SQLite, MySQL, PostgreSQL)
- ✅ Real-time schema detection and visualization
- ✅ AI-powered SQL generation with GPT-5
- ✅ Beautiful, responsive UI with modern design
- ✅ Comprehensive error handling
- ✅ Read-only safety guarantees
- ✅ Sample database included for quick testing
- ✅ Production-ready code structure

## 📄 License

This project is part of the Emergent platform.

## 🤝 Support

For issues or questions, please contact Emergent support.

---

**Built with ❤️ using React, FastAPI, and OpenAI GPT-5**
