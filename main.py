import os
import uuid
from dotenv import load_dotenv
import pdfplumber
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from tasks import run_all_tasks

load_dotenv()

app = FastAPI(
    title="Financial Document Analyzer",
    description="Multi-Agent AI Financial PDF Analyzer",
    version="3.0.0",
)


def extract_text_from_pdf(file_path: str) -> str:
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text.strip()


@app.get("/")
async def root():
    return {"message": "Financial Document Analyzer API is running 🚀"}


@app.post("/analyze")
async def analyze_document(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights"),
):
    file_id = str(uuid.uuid4())
    os.makedirs("data", exist_ok=True)
    file_path = f"data/{file_id}_{file.filename}"

    try:
        # Save PDF
        with open(file_path, "wb") as f:
            f.write(await file.read())

        # Extract text
        document_text = extract_text_from_pdf(file_path)

        if not document_text:
            raise HTTPException(
                status_code=400,
                detail="No text found. PDF may be scanned or image-based."
            )

        # Run Multi-Agent Pipeline
        results = run_all_tasks(
            document_text=document_text,
            query=query.strip()
        )
        print("\n" + "="*50)
        print("📄 FILE:", file.filename)
        print("🔎 QUERY:", query)
        print("="*50)

        print("\n VERIFICATION:\n", results["verification"])
        print("\n FINANCIAL ANALYSIS:\n", results["analysis"])
        print("\n INVESTMENT ANALYSIS:\n", results["investment"])
        print("\n RISK ASSESSMENT:\n", results["risk"])
        print("="*50 + "\n")

        return {
            "status": "success",
            "file_name": file.filename,
            "query": query,
            "results": {
                "verification": results["verification"],
                "financial_analysis": results["analysis"],
                "investment_analysis": results["investment"],
                "risk_assessment": results["risk"],
            }
        }

    except Exception as e:
        import traceback
        print("FULL ERROR:\n", traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)