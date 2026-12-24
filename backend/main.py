import json
import os
from io import StringIO
from pathlib import Path
from typing import Optional

import pandas as pd
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI(
    title="Tracera — AI Root Cause Analysis API",
    description="Analyzes sales, inventory, and complaints CSVs to detect root causes of revenue drops.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_csv_from_path(filename: str) -> pd.DataFrame:
    path = DATA_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"File not found: {filename}")
    return pd.read_csv(path)


def run_pandas_analysis(
    sales_df: pd.DataFrame,
    inventory_df: pd.DataFrame,
    complaints_df: pd.DataFrame,
) -> dict:
    # Normalize column names
    sales_df.columns = [c.strip().lower() for c in sales_df.columns]
    inventory_df.columns = [c.strip().lower() for c in inventory_df.columns]
    complaints_df.columns = [c.strip().lower() for c in complaints_df.columns]

    # Merge sales with inventory and complaints count
    complaint_counts = (
        complaints_df.groupby(["product_id", "region"])
        .size()
        .reset_index(name="complaint_count")
    )

    merged = sales_df.merge(inventory_df, on="product_id", how="left").merge(
        complaint_counts, on=["product_id", "region"], how="left"
    )
    merged["complaint_count"] = merged["complaint_count"].fillna(0).astype(int)

    # Identify worst affected row
    worst = merged.sort_values(by="revenue_drop_percentage", ascending=False).iloc[0]

    # Collect sample issues for worst product/region
    issues = complaints_df[
        (complaints_df["product_id"] == worst["product_id"])
        & (complaints_df["region"] == worst["region"])
    ]["issue"].tolist()

    # Determine deterministic root cause
    if str(worst.get("status", "")).lower() == "out of stock" or worst.get("stock_level", 1) == 0:
        primary_cause = f"Stockout of {worst['product_id']} in {worst['region']}"
        recommendation = (
            f"Prioritize immediate restocking of {worst['product_id']} for the {worst['region']} "
            f"region and set automated low-stock alerts."
        )
    elif worst["complaint_count"] > 0:
        primary_cause = f"Customer complaints affecting {worst['product_id']} in {worst['region']}"
        recommendation = (
            f"Investigate recurring operational issues ({', '.join(issues)}) in {worst['region']}."
        )
    else:
        primary_cause = f"Demand fluctuation for {worst['product_id']} in {worst['region']}"
        recommendation = "Review pricing, promotions, and regional demand trends."

    return {
        "summary": {
            "affected_region": str(worst["region"]),
            "product_id": str(worst["product_id"]),
            "revenue_drop_percentage": float(worst["revenue_drop_percentage"]),
            "stock_status": str(worst.get("status", "Unknown")),
            "stock_level": int(worst.get("stock_level", 0)),
            "complaint_count": int(worst["complaint_count"]),
        },
        "root_cause_analysis": {
            "primary_cause": primary_cause,
            "supporting_issues": issues,
            "recommendation": recommendation,
        },
        "records": merged.to_dict(orient="records"),
    }


def enrich_with_gemini(analysis: dict) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        analysis["ai_insights"] = {
            "source": "rule_based_fallback",
            "note": "GEMINI_API_KEY not set; returned deterministic Pandas root-cause report.",
        }
        return analysis

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        prompt = (
            "You are a senior business data analyst. Given the following JSON root-cause "
            "analysis, return ONLY valid JSON with keys: 'executive_summary' (2 sentences) "
            "and 'action_items' (list of 3 short strings).\n\n"
            f"{json.dumps(analysis['summary'])}\n"
            f"Primary cause: {analysis['root_cause_analysis']['primary_cause']}\n"
            f"Issues: {analysis['root_cause_analysis']['supporting_issues']}"
        )
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        parsed = json.loads(response.text.strip().removeprefix("```json").removesuffix("```").strip())
        analysis["ai_insights"] = {"source": "gemini", **parsed}
    except Exception as exc:
        analysis["ai_insights"] = {
            "source": "rule_based_fallback",
            "note": f"Gemini call unavailable ({type(exc).__name__}); fallback used.",
        }

    return analysis


@app.get("/")
def health_check():
    return {"status": "ok", "service": "Tracera Root Cause Analysis API"}


@app.get("/analyze/sample")
def analyze_sample_data():
    sales_df = load_csv_from_path("sales.csv")
    inventory_df = load_csv_from_path("inventory.csv")
    complaints_df = load_csv_from_path("complaints.csv")
    analysis = run_pandas_analysis(sales_df, inventory_df, complaints_df)
    return enrich_with_gemini(analysis)


@app.post("/analyze/upload")
async def analyze_uploaded_csvs(
    sales_file: UploadFile = File(...),
    inventory_file: UploadFile = File(...),
    complaints_file: UploadFile = File(...),
    use_ai: Optional[bool] = True,
):
    try:
        sales_df = pd.read_csv(StringIO((await sales_file.read()).decode("utf-8")))
        inventory_df = pd.read_csv(StringIO((await inventory_file.read()).decode("utf-8")))
        complaints_df = pd.read_csv(StringIO((await complaints_file.read()).decode("utf-8")))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid CSV file: {exc}")

    analysis = run_pandas_analysis(sales_df, inventory_df, complaints_df)
    return enrich_with_gemini(analysis) if use_ai else analysis