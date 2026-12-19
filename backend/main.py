
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.cors import CORSMiddleware
from agents.log_analysis_agent import analyze_logs
from tools.log_reader import read_logs
from coordinator import run_full_investigation

# Supabase cloud integration
from monitoring.cloud_logger import initialize_supabase


app = FastAPI(
    title="SENTINEL AI API",
    description="Multi-Agent Application Incident Investigation System",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://sentinelai-hack.vercel.app",
        "https://sentinelai-git-main-rakesh-kurimetis-projects.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Allow requests from the React frontend

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "https://sentinelai-hack.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "SENTINEL AI Backend is running",
        "status": "online"
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "SENTINEL AI Backend"
    }


# --------------------------------------------------
# LOCAL APPLICATION LOGS
# --------------------------------------------------

@app.get("/api/logs")
def get_logs():
    try:
        logs = read_logs()

        return {
            "total_logs": len(logs),
            "logs": logs
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to read local logs: {str(error)}"
        )


# --------------------------------------------------
# SUPABASE CLOUD LOGS
# --------------------------------------------------

@app.get("/api/cloud-logs")
def get_cloud_logs(
    limit: int = Query(default=100, ge=1, le=500),
    severity: int | None = Query(default=None, ge=1, le=10)
):
    try:
        # Initialize Supabase client
        supabase = initialize_supabase()

        # Build cloud log query
        query = (
            supabase
            .table("sentinel_logs")
            .select("*")
        )

        # Optional severity filter
        if severity is not None:
            query = query.eq("severity", severity)

        # Latest logs first
        response = (
            query
            .order("timestamp", desc=True)
            .limit(limit)
            .execute()
        )

        logs = response.data or []

        return {
            "status": "success",
            "source": "Supabase",
            "total_logs": len(logs),
            "logs": logs
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to retrieve cloud logs: {str(error)}"
        )


# --------------------------------------------------
# AI LOG ANALYSIS
# --------------------------------------------------

@app.post("/api/analyze-logs")
def analyze_application_logs():
    try:
        report = analyze_logs()

        return {
            "status": "success",
            "report": report
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Log analysis failed: {str(error)}"
        )


# --------------------------------------------------
# FULL MULTI-AGENT INVESTIGATION
# --------------------------------------------------

@app.post("/api/investigate")
def investigate_incident():
    try:
        result = run_full_investigation()
        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Incident investigation failed: {str(error)}"
        )
