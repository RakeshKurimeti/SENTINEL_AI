
import os
from dotenv import load_dotenv
from google import genai

from tools.log_reader import read_logs, filter_important_logs

# Load environment variables
load_dotenv()

# Initialize Gemini client
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError("GOOGLE_API_KEY is missing from .env")

client = genai.Client(api_key=api_key)


def analyze_logs():

    # 1. Read application logs
    logs = read_logs()

    # 2. Filter errors and warnings
    important_logs = filter_important_logs(logs)

    # 3. Prepare logs for Gemini
    log_data = "\n".join(
        f"{log['timestamp']} | {log['service']} | "
        f"{log['level']} | {log['message']}"
        for log in important_logs
    )

    # 4. Prepare investigation prompt
    prompt = f"""
    You are a professional software incident investigation agent.

    Analyze these application logs:

    {log_data}

    Your tasks:
    1. Identify the affected services.
    2. Explain the errors and warnings.
    3. Identify the most likely root cause.
    4. Explain the possible application impact.
    5. Suggest investigation and resolution steps.

    Distinguish confirmed evidence from hypotheses.
    Do not claim that any fix has been executed.
    """

    # 5. Send logs to Gemini
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text
