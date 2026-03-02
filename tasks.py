from agents import (
    run_verifier,
    run_financial_analyst,
    run_investment_analyst,
    run_risk_analyst
)


def run_all_tasks(document_text: str, query: str) -> dict:
    """
    Runs all AI agents sequentially (Multi-Agent Pipeline)
    """

    # 1. Document Verification
    verification = run_verifier(document_text)

    # 2. Financial Analysis
    analysis = run_financial_analyst(document_text)

    # 3. Investment Analysis
    investment = run_investment_analyst(document_text, query)

    # 4. Risk Assessment
    risk = run_risk_analyst(document_text)

    return {
        "verification": verification,
        "analysis": analysis,
        "investment": investment,
        "risk": risk
    }