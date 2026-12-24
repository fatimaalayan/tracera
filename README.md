# Tracera — Root Cause Analysis API

> A FastAPI and Pandas backend that analyzes sales, inventory, and customer complaint CSV files to identify likely causes of revenue drops, with optional Gemini AI summarization and a deterministic fallback.

---

## Current Status

This repository currently provides a **working backend API** and sample datasets. The `frontend/` directory contains initial configuration scaffolding only (`tsconfig.json`, `next-env.d.ts`, `public/`) and does not yet include an implemented UI.

---

## Key Features

* **Multi-CSV Analysis:** Merges `sales`, `inventory`, and `complaints` CSV datasets using Pandas on `product_id` and `region` to identify the worst-affected product and region.
* **Deterministic Root-Cause Logic:** Classifies the primary cause based on stock status/level (stockout), recurring customer complaints, or demand fluctuation, and generates a corresponding recommendation.
* **Optional AI Insights (with Fallback):** Uses the Google GenAI SDK (`gemini-2.5-flash`) to generate a short executive summary and 3 action items when `GEMINI_API_KEY` is configured. Automatically falls back to the deterministic Pandas report if no key is set or if the API call fails.
* **Sample & Upload Endpoints:** Run analysis immediately on bundled sample datasets or upload custom CSV files via HTTP.

---

## Tech Stack

* **Backend:** Python, FastAPI, Uvicorn
* **Data Processing:** Pandas
* **AI Integration:** Google GenAI SDK (`gemini-2.5-flash`)
* **Configuration & Security:** `python-dotenv`, `.env.example`, `.gitignore`

---

## Repository Structure

```text
tracera/
├── backend/
│   ├── main.py              # FastAPI app, Pandas analysis logic, Gemini integration
│   └── requirements.txt     # Python dependencies
├── data/
│   ├── sales.csv            # Sample sales revenue drop data
│   ├── inventory.csv        # Sample stock status and levels
│   ├── complaints.csv       # Sample customer complaints
│   └── mock_data.json       # Sample structured mock payload
├── frontend/                # Frontend scaffolding (UI not yet implemented)
├── .env.example             # Environment variable template
├── .gitignore
├── LICENSE                  # MIT License
└── README.md
```

---

## Getting Started

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/fatimaalayan/tracera.git](https://github.com/fatimaalayan/tracera.git)
   cd tracera
   ```

2. **Install backend dependencies:**
   ```bash
   pip install -r backend/requirements.txt
   ```

3. **Configure environment variables (optional):**
   Copy `.env.example` to `.env` and add your Gemini API key if you want AI-generated summaries:
   ```text
   GEMINI_API_KEY=your_gemini_api_key_here
   ```
   *(The API runs normally without a key using the rule-based fallback.)*

4. **Run the server:**
   ```bash
   uvicorn backend.main:app --reload
   ```

---

## API Endpoints

* **`GET /`** — Health check returning service status.
* **`GET /analyze/sample`** — Runs root-cause analysis on the sample CSV files in `data/`.
* **`POST /analyze/upload`** — Accepts three uploaded CSV files (`sales_file`, `inventory_file`, `complaints_file`) and an optional query parameter `use_ai` (`true` by default).

Interactive API documentation is available locally at `/docs` once the server is running.

---

## Expected CSV Columns

* **`sales.csv`:** `product_id`, `region`, `revenue_drop_percentage`
* **`inventory.csv`:** `product_id`, `status`, `stock_level`
* **`complaints.csv`:** `product_id`, `region`, `issue`

---

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
