# ClinicalGuard AI 🛡️🔬
**AI-Powered Clinical Trial Data Quality Monitoring Platform**

[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![Django 5.0](https://img.shields.io/badge/Django-5.0-green.svg)](https://www.djangoproject.com/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Isolation_Forest-orange.svg)](https://scikit-learn.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📌 Project Overview

**ClinicalGuard AI** is an enterprise-grade SaaS web platform engineered for Clinical Data Managers, Medical Monitors, and Biostatisticians at pharmaceutical companies (e.g. Pfizer, Roche, Novartis, IQVIA). It automates clinical trial data quality monitoring across multi-center Phase II/III studies by combining:

1. **Deterministic Rule Validation Engine**: Performs domain-specific medical range, sequence, and logic checks.
2. **AI Isolation Forest Anomaly Detection**: Identifies multivariate statistical outliers across vitals and lab panels.
3. **Hybrid Risk Score Engine (0–100)**: Combines weighted rule penalty points with machine learning anomaly decision scores into clear risk tiers (*Green*, *Yellow*, *Orange*, *Red*).
4. **Explainable AI (XAI) Generator**: Produces human-readable clinical justifications and recommended data management actions for every flagged record.
5. **Interactive Reviewer Workspace**: Provides DataTables filtering, audit comments, decision logging, and export options (PDF, Excel, CSV).

---

## 🔄 Project Workflow Architecture

```
Landing / Login Page
       │
       ▼
Upload Dataset (.csv, .xlsx, .json) or 1-Click Load Sample Dataset
       │
       ▼
Dataset Metadata & Schema Engine (20-row preview, missing/duplicate %)
       │
       ├──► Rule Validation Engine (Age, BP, HR, Dose, Dates, Pregnancy logic)
       │
       ├──► AI Machine Learning Engine (Scikit-Learn Isolation Forest)
       │
       ▼
Hybrid Risk Scoring Engine (0-100 Risk Score & Level Tiers)
       │
       ▼
Explainable AI (XAI) Generator (Natural Language Clinical Justifications)
       │
       ▼
Executive Dashboard & Reviewer Workspace (DataTables, Filters, Action Modals)
       │
       ▼
Export Reports (PDF Summary, Formatted Excel .xlsx, CSV Data)
```

---

## 🚀 Key Features

* **Multi-Format Ingestion**: Supports `.csv`, `.xlsx`, and `.json` file formats.
* **Prepackaged Benchmark Dataset**: Includes a 2,000-record clinical trial dataset with embedded data quality anomalies for instant testing.
* **Configurable Validation Rules**: Validates demographic ranges, vitals boundaries, dose non-negativity, visit chronological sequences, and cross-field logic (e.g. Pregnant males).
* **Isolation Forest ML Model**: Unsupervised outlier detection with feature importance attribution.
* **Interactive Data Reviewer Workspace**: Filter by Risk Level (*Red*, *Orange*, *Yellow*, *Green*) or Status (*Open*, *Accepted*, *Rejected*, *Resolved*).
* **Exporting Capabilities**: Instant download of executive PDF reports, formatted Excel spreadsheets, and CSV exports.

---

## 📁 Project Structure

```
clinical_guard_ai/
│
├── clinical_guard/           # Django core configuration (settings, urls, wsgi)
├── accounts/                 # User authentication (Login, Register, Profile)
├── upload/                   # Ingestion service, file metadata, schema analysis
├── validation/               # Rule engine & clinical domain checks
├── anomaly/                  # Isolation Forest AI machine learning module
├── risk/                     # Hybrid 0-100 risk score engine & XAI generator
├── dashboard/                # Analytics dashboard, reviewer table & audit logs
├── reports/                  # Report generators (PDF, Excel, CSV)
├── sample_data/              # Included 2,000-record benchmark datasets (.csv, .xlsx, .json)
├── templates/                # Responsive HTML5 Bootstrap 5 templates
├── static/                   # CSS, JS, Chart.js, DataTables assets
├── Dockerfile                # Production Docker container
├── docker-compose.yml        # Docker composition setup
├── Procfile                  # Gunicorn web server process file
├── runtime.txt               # Python 3.11.9 runtime
├── requirements.txt          # Pinned Python dependencies
└── README.md                 # Project documentation
```

---

## 🛠️ Local Setup & Installation

### 1. Clone & Navigate
```bash
git clone https://github.com/your-org/clinical-guard-ai.git
cd clinical-guard-ai
```

### 2. Set Up Virtual Environment
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Apply Migrations & Create Superuser
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Run Development Server
```bash
python manage.py runserver
```
Navigate to `http://127.0.0.1:8000/` in your browser.

---

## ☁️ Deployment Guide

### Deploying on Render (Recommended)

1. Create a new **Web Service** on [Render](https://render.com/).
2. Connect your GitHub repository.
3. Configure settings:
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
   - **Start Command**: `gunicorn clinical_guard.wsgi:application`
4. Add Environment Variables:
   - `SECRET_KEY`: `your-secure-production-secret-key`
   - `DEBUG`: `False`
   - `ALLOWED_HOSTS`: `.onrender.com`

---

## 📄 License

This project is licensed under the MIT License - see the `LICENSE` file for details.
