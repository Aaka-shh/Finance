import os
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("OPENROUTER_MODEL", "google/gemma-3-12b-it:free")

if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY is missing in .env file")


def call_openrouter(system_prompt: str, user_prompt: str) -> str:
    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "Financial Document Analyzer"
    }

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.3,
        "max_tokens": 800
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=120)

        if response.status_code != 200:
            print("🔴 OpenRouter Status:", response.status_code)
            print("🔴 OpenRouter Response:", response.text)
            raise Exception(f"OpenRouter API Error: {response.text}")

        data = response.json()

        if "choices" not in data:
            raise Exception(f"Invalid API Response: {data}")

        return data["choices"][0]["message"]["content"]

    except requests.exceptions.RequestException as e:
        raise Exception(f"API Request Failed: {str(e)}")


# ===== SYSTEM PROMPTS =====
VERIFIER_SYSTEM = """You are a Financial Document Verification Expert.
Check if the uploaded file is a real financial document (annual report, balance sheet, income statement, etc).
Identify missing data, inconsistencies, and suspicious formatting.
Return a professional verification summary.
"""

FINANCIAL_ANALYST_SYSTEM = """You are a CFA-level Financial Analyst.
Analyze:
- Revenue
- Profitability
- Financial trends
- Key metrics
Provide professional structured insights based only on the document.
"""

INVESTMENT_ANALYST_SYSTEM = """You are a Senior Investment Analyst.
Evaluate:
- Investment potential
- Growth signals
- ROI indicators
- Strategic recommendations
Give data-backed insights only.
"""

RISK_ANALYST_SYSTEM = """You are a Financial Risk Expert.
Analyze:
- Liquidity risk
- Debt risk
- Market risk
- Operational risk
Provide a structured risk report.
"""


# ===== AGENT FUNCTIONS (TOKEN SAFE) =====
MAX_CHARS = 8000  # prevent 400 error due to large payload


def safe_text(text: str) -> str:
    return text[:MAX_CHARS]


def run_verifier(document_text: str) -> str:
    user_prompt = f"Verify this financial document:\n\n{safe_text(document_text)}"
    return call_openrouter(VERIFIER_SYSTEM, user_prompt)


def run_financial_analyst(document_text: str) -> str:
    user_prompt = f"Perform deep financial analysis:\n\n{safe_text(document_text)}"
    return call_openrouter(FINANCIAL_ANALYST_SYSTEM, user_prompt)


def run_investment_analyst(document_text: str, query: str) -> str:
    user_prompt = f"""
User Query: {query}

Document Content:
{safe_text(document_text)}
"""
    return call_openrouter(INVESTMENT_ANALYST_SYSTEM, user_prompt)


def run_risk_analyst(document_text: str) -> str:
    user_prompt = f"Assess financial risks:\n\n{safe_text(document_text)}"
    return call_openrouter(RISK_ANALYST_SYSTEM, user_prompt)