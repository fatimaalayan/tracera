# Tracera — AI Root Cause Analysis Dashboard

> **Full-stack web application that transforms raw sales CSV data into automated root-cause insights and recommendations.**

**Tracera** helps eliminate manual spreadsheet digging when sales drop in a specific region. It combines a FastAPI and Pandas backend with Google Gemini AI to identify anomalies, explain likely root causes, and surface actionable recommendations in seconds.

---

## Key Features

* **Multi-File CSV Upload:** Drag, drop, and analyze multiple sales datasets simultaneously through a clean interface.
* **Powered by Gemini:** Uses Google Gemini (`Gemini-3.6-flash`) to spot anomalies, recognize patterns, and generate structured insights.
* **Automated Root Cause Detection:** Goes beyond descriptive charts to pinpoint *why* a drop happened, not just *that* it happened.
* **Failure-Resilient Architecture:** Built with structured JSON fallbacks so the app stays stable if external API calls fail.
* **Modern Tech Stack:** Fast FastAPI backend paired with a responsive React 18 frontend.

---

## Tech Stack

* **Backend:** Python, FastAPI, Pandas, Google GenAI SDK
* **Frontend:** React 18, JavaScript, CSS3
* **DevOps & Security:** Git, GitHub, environment-based configuration (`.env`)

---

## Getting Started

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/fatimaalayan/tracera.git](https://github.com/fatimaalayan/tracera.git)
   ```
