
const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
// Check backend health
export async function getHealth() {
  const response = await fetch(`${API_BASE_URL}/health`);

  if (!response.ok) {
    throw new Error("Backend health check failed");
  }

  return response.json();
}

// Fetch application logs
export async function getLogs() {
  const response = await fetch(`${API_BASE_URL}/api/logs`);

  if (!response.ok) {
    throw new Error("Unable to fetch application logs");
  }

  const data = await response.json();

  return data.logs.map((log, index) => ({
    id: `LOG-${String(index + 1).padStart(4, "0")}`,
    time: new Date(log.timestamp).toLocaleTimeString("en-GB"),
    source: log.service,
    level: log.level,
    message: log.message,
    host: "Application server",
  }));
}

// Run Gemini log analysis only
export async function analyzeLogs() {
  const response = await fetch(
    `${API_BASE_URL}/api/analyze-logs`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
    }
  );

  if (!response.ok) {
    throw new Error("Log analysis failed");
  }

  return response.json();
}

// Run complete multi-agent investigation
export async function runInvestigation() {
  const response = await fetch(
    `${API_BASE_URL}/api/investigate`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
    }
  );

  if (!response.ok) {
    let errorMessage = "Full incident investigation failed";

    try {
      const errorData = await response.json();
      errorMessage = errorData.detail || errorMessage;
    } catch {
      // Keep the default error message
    }

    throw new Error(errorMessage);
  }

  return response.json();
}

// Fetch real-time monitoring logs from Supabase through FastAPI
export async function getCloudLogs({ limit = 100, severity } = {}) {
  const params = new URLSearchParams({
    limit: String(limit),
  });

  if (
    severity !== undefined &&
    severity !== null &&
    severity !== "All"
  ) {
    params.set("severity", String(severity));
  }

  const response = await fetch(
    `${API_BASE_URL}/api/cloud-logs?${params.toString()}`
  );

  if (!response.ok) {
    let errorMessage = "Unable to fetch Supabase cloud logs";

    try {
      const errorData = await response.json();
      errorMessage = errorData.detail || errorMessage;
    } catch {
      // Keep default error message
    }

    throw new Error(errorMessage);
  }

  const data = await response.json();

  return (data.logs || []).map((log) => ({
    id: log.log_id,
    time: new Date(log.timestamp).toLocaleTimeString("en-GB"),
    timestamp: log.timestamp,
    source: log.service,
    level: log.level,
    severity: Number(log.severity),
    message: log.message,
    host: "Supabase Cloud",
  }));
}
