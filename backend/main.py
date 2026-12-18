from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from tools import search_web, search_database
from database import test_database_connection

app = FastAPI(
    title="Tool Calling AI Assistant",
    description="AI assistant with Web Search and Database Calling",
    version="1.0"
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ----------------------------------
# HOME ROUTE
# ----------------------------------

@app.get("/")
def home():

    return {
        "message": "Tool Calling AI Backend is running!"
    }


# ----------------------------------
# DATABASE CONNECTION TEST
# ----------------------------------

@app.get("/health/database")
def database_health():

    connected = test_database_connection()

    if not connected:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )

    return {
        "status": "connected",
        "database": "Supabase PostgreSQL"
    }


# ----------------------------------
# WEB SEARCH API
# ----------------------------------

@app.post("/web-search")
async def web_search(request: Request):

    try:
        data = await request.json()

        question = data.get("question", "").strip()

        if not question:
            raise HTTPException(
                status_code=400,
                detail="Please enter a question"
            )

        answer = search_web(question)

        return {
            "tool": "web_search",
            "question": question,
            "answer": answer
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Web search failed. Check backend logs."
        )


# ----------------------------------
# DATABASE SEARCH API
# ----------------------------------

@app.post("/db-search")
async def database_search(request: Request):

    try:
        data = await request.json()

        question = data.get("question", "").strip()

        if not question:
            raise HTTPException(
                status_code=400,
                detail="Please enter a question"
            )

        answer = search_database(question)

        return {
            "tool": "database",
            "question": question,
            "answer": answer
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Database search failed. Check backend logs."
        )
