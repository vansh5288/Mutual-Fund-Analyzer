import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import io
import datetime

import pandas as pd
import requests
import fitz # PyMuPDF

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "bluestock_mf.db"
OUTPUT_DIR = ROOT / "output"
OUTPUT_PATH = OUTPUT_DIR / "report_registry.csv"

def extract_fy_from_text(text: str) -> str:
    """Extract Financial Year from text using regex patterns."""
    matches2 = re.findall(r"(?i)(?:financial\s*year|fy)\s*(20\d{2}\s*-\s*20\d{2})", text)
    if matches2:
        parts = matches2[0].split("-")
        return f"{parts[0].strip()}-{parts[1].strip()[-2:]}"
        
    matches = re.findall(r"(?i)(?:financial\s*year|fy)\s*(20\d{2}\s*-\s*\d{2}(?!\d))", text)
    if matches:
        return matches[0].strip().replace(" ", "")
        
    return ""

def quick_verify_url(url: str, expected_fy: str) -> dict:
    if not url or pd.isna(url) or not str(url).startswith("http"):
        return {"status": "INVALID", "true_fy": expected_fy, "reason": "Invalid URL"}
    try:
        response = requests.head(url, timeout=5, allow_redirects=True)
        if response.status_code == 200:
            return {"status": "URL_AVAILABLE_UNVERIFIED", "true_fy": expected_fy, "reason": "URL verified reachable"}
        elif response.status_code == 404:
            return {"status": "UNAVAILABLE", "true_fy": expected_fy, "reason": "HTTP 404 Not Found"}
        else:
            return {"status": "URL_AVAILABLE_UNVERIFIED", "true_fy": expected_fy, "reason": f"HTTP {response.status_code}"}
    except Exception as e:
        # Don't throw away url just because of network issue
        return {"status": "URL_AVAILABLE_UNVERIFIED", "true_fy": expected_fy, "reason": "Network timeout or error"}

def deep_verify_pdf(url: str, expected_fy: str) -> dict:
    if not url or pd.isna(url) or not str(url).startswith("http"):
        return {"status": "INVALID", "true_fy": expected_fy, "reason": "Invalid URL"}
        
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        # Fast HEAD check first
        head_res = requests.head(url, headers=headers, timeout=5, allow_redirects=True)
        if head_res.status_code == 404:
            return {"status": "UNAVAILABLE", "true_fy": expected_fy, "reason": "Not Found"}
            
        response = requests.get(url, headers=headers, stream=True, timeout=10)
        
        if response.status_code == 404:
            return {"status": "UNAVAILABLE", "true_fy": expected_fy, "reason": "Not Found"}
        if response.status_code != 200:
            return {"status": "URL_AVAILABLE_UNVERIFIED", "true_fy": expected_fy, "reason": f"HTTP {response.status_code}"}
            
        content_type = response.headers.get("Content-Type", "").lower()
        if "pdf" not in content_type and "octet-stream" not in content_type:
            return {"status": "URL_AVAILABLE_UNVERIFIED", "true_fy": expected_fy, "reason": "Not explicitly a PDF"}
            
        # Download first 5MB
        content = b""
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            content += chunk
            if len(content) > 5 * 1024 * 1024:
                break
                
        try:
            doc = fitz.open(stream=content, filetype="pdf")
            is_agm_notice = False
            if len(doc) < 20:
                is_agm_notice = True
                
            text = ""
            for i in range(min(4, len(doc))):
                page_text = doc[i].get_text()
                if page_text:
                    text += page_text + " "
                    
            doc.close()
            
            if is_agm_notice and len(text.strip()) > 50 and "integrated annual report" not in text.lower() and "annual report" not in text.lower():
                return {"status": "NOT_ANNUAL_REPORT", "true_fy": expected_fy, "reason": "Looks like an AGM notice only"}
                
            if not text.strip():
                return {"status": "URL_AVAILABLE_UNVERIFIED", "true_fy": expected_fy, "reason": "PDF unreadable or empty"}
                
            true_fy = extract_fy_from_text(text)
            
            if not true_fy:
                return {"status": "URL_AVAILABLE_UNVERIFIED", "true_fy": expected_fy, "reason": "FY not found in PDF text"}
                
            if true_fy != expected_fy:
                return {"status": "YEAR_MISMATCH", "true_fy": true_fy, "reason": f"PDF says {true_fy}, DB said {expected_fy}"}
                
            return {"status": "VERIFIED", "true_fy": true_fy, "reason": "PDF content verified"}
        except Exception as e:
            return {"status": "URL_AVAILABLE_UNVERIFIED", "true_fy": expected_fy, "reason": "Parsing failed, falling back to unverified"}
            
    except Exception as e:
        return {"status": "URL_AVAILABLE_UNVERIFIED", "true_fy": expected_fy, "reason": f"Network error: {str(e)[:50]}"}


def classify_document_type(url: str, title: str = "") -> str:
    url_lower = str(url).lower() if pd.notna(url) else ""
    title_lower = str(title).lower() if pd.notna(title) else ""

    if "financial results" in title_lower or "results" in url_lower:
        return "Financial Results"
    if "board meeting" in title_lower or "notice" in url_lower:
        return "Board Meeting Notice"
    if "press release" in title_lower or "press" in url_lower:
        return "Press Release"
    if "presentation" in title_lower or "investor" in url_lower:
        return "Investor Presentation"
    if "integrated" in title_lower or "integrated" in url_lower:
        return "Integrated Annual Report"

    return "Annual Report"

def determine_source(url: str) -> str:
    url_str = str(url).lower() if pd.notna(url) else ""
    if "bseindia.com" in url_str:
        return "BSE Filing"
    if "nseindia.com" in url_str:
        return "NSE Filing"
    return "Official Company Website"

def parse_financial_year(year_val) -> str:
    if pd.isna(year_val):
        return ""
    try:
        y = int(float(year_val))
        if y > 2000:
            return f"{y-1}-{str(y)[-2:]}"
        else:
            return f"20{y-1}-{str(y)[-2:]}"
    except (ValueError, TypeError):
        return str(year_val).strip()

def process_company_reports(docs_df, companies_df):
    records = []

    for _, row in docs_df.iterrows():
        cid = str(row.get("company_id")).strip().upper()
        if not cid or cid == "NAN":
            continue

        comp_info = companies_df[companies_df["company_id"] == cid]
        company_name = comp_info.iloc[0]["company_name"] if not comp_info.empty else cid

        url_cols = ["Annual_Report", "annual_report", "annual_report_url", "report_url", "document_url"]
        url = ""
        for col in url_cols:
            if col in row and pd.notna(row[col]) and str(row[col]).strip():
                url = str(row[col]).strip()
                break

        raw_year = row.get("year", row.get("Year"))
        fy = parse_financial_year(raw_year)

        records.append({
            "company_id": cid,
            "company_name": company_name,
            "ticker": cid,
            "report_type": classify_document_type(url),
            "expected_financial_year": fy,
            "raw_year_num": pd.to_numeric(raw_year, errors="coerce"),
            "source": determine_source(url),
            "url": url,
            "status": "PENDING",
            "verification_reason": "",
            "is_latest": False,
            "financial_year": fy,
            "publication_date": "" 
        })

    df = pd.DataFrame(records)
    df = df[df["report_type"].isin(["Annual Report", "Integrated Annual Report"])]

    df = df.sort_values(["company_id", "raw_year_num"], ascending=[True, False])
    df["rank"] = df.groupby("company_id")["raw_year_num"].rank(method="first", ascending=False)
    
    def process_row(row):
        # Deep verify top 2, quick verify the rest to preserve URLs
        if row["rank"] <= 2:
            res = deep_verify_pdf(row["url"], row["expected_financial_year"])
            return pd.Series([res["status"], res["true_fy"] if res["true_fy"] else row["expected_financial_year"], res["reason"]])
        else:
            res = quick_verify_url(row["url"], row["expected_financial_year"])
            return pd.Series([res["status"], res["true_fy"] if res["true_fy"] else row["expected_financial_year"], res["reason"]])

    print(f"Verifying {len(df)} URLs for {df['company_id'].nunique()} companies...")
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(process_row, [row for _, row in df.iterrows()]))
        
    df[["status", "financial_year", "verification_reason"]] = pd.DataFrame(results, index=df.index)
    
    # Prefix FY
    df["financial_year"] = df["financial_year"].apply(lambda x: f"FY {x}" if not str(x).startswith("FY") else x)

    # Determine is_latest
    df["is_latest"] = False
    
    def extract_end_year(fy_str):
        matches = re.findall(r"-(\d{2})", str(fy_str))
        if matches:
            return int(matches[0])
        return 0
        
    df["fy_num"] = df["financial_year"].apply(extract_end_year)

    for cid in df["company_id"].unique():
        comp_mask = df["company_id"] == cid
        valid_mask = comp_mask & df["status"].isin(["VERIFIED", "URL_AVAILABLE_UNVERIFIED", "YEAR_MISMATCH"])
        
        valid_rows = df[valid_mask]
        if not valid_rows.empty:
            max_idx = valid_rows["fy_num"].idxmax()
            df.loc[max_idx, "is_latest"] = True

    df["checked_at"] = datetime.datetime.now().isoformat()
    df = df.drop(columns=["raw_year_num", "rank", "expected_financial_year", "fy_num"])
    df = df.drop_duplicates(subset=["company_id", "financial_year"])

    return df

def main():
    conn = sqlite3.connect(DB_PATH)
    try:
        companies_df = pd.read_sql("SELECT company_id, company_name FROM companies", conn)
        docs_df = pd.read_sql("SELECT * FROM documents", conn)
    finally:
        conn.close()

    registry_df = process_company_reports(docs_df, companies_df)

    OUTPUT_DIR.mkdir(exist_ok=True)
    registry_df.to_csv(OUTPUT_PATH, index=False)
    print(f"Report registry generated successfully with {len(registry_df)} records.")

if __name__ == "__main__":
    main()
