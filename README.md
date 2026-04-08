# 🏛️ Vaakeel AI — Legal Assistant

Vaakeel AI is an intelligent AI-powered legal assistant designed to help users understand legal issues, get guidance based on Indian law, and manage their legal cases efficiently.

---

## 🚀 Features

- 💬 Natural language legal conversation
- ⚖️ Legal guidance based on Indian laws
- 📄 Extracts key facts from legal problems/documents
- 🧠 Multi-agent AI architecture using Google ADK
- 💾 Save & manage legal cases (Firestore database)
- ☁️ Deployable on Google Cloud Run
- ⚡ Fast backend using FastAPI
- 🔄 Modular and scalable design

---

## 🛠️ Tech Stack

- Python
- FastAPI
- Google ADK (Agent Development Kit)
- Google Cloud Run
- Firestore (NoSQL Database)
- Uvicorn
- Pydantic

---

## 🧠 Architecture
root_agent (Orchestrator)
├── vaakeel_pipeline (SequentialAgent)
│ ├── document_extractor (extracts facts)
│ └── legal_advisor (gives legal advice)
└── case_manager (handles Firestore storage)


---

## 📂 Project Structure
.
├── agent.py # Multi-agent logic (ADK)
├── app.py # FastAPI entry point
├── requirements.txt
├── Dockerfile
├── .env
└── README.md

---

## ⚙️ Installation

```bash
git clone <your-repo-url>
cd vaakeel_ai

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

▶️ Run Locally
Option 1: ADK Web UI
adk web

☁️ Deploy to Google Cloud Run
gcloud run deploy vaakeel-ai \
--source. \
--region asia-south1 \
--platform managed \
--allow-unauthenticated \
--service-account=$SERVICE_ACCOUNT \
--set-env-vars GOOGLE_CLOUD_PROJECT=$PROJECT_ID,MODEL=gemini-1.5-flash

#📌 Usage
#Start the application
#Open the provided URL
#Enter your legal issue
#Get:
#Extracted facts
#Legal advice
#Case tracking

{"error": "Fail to load 'vaakeel_ai' module. cannot import name 'agent' from partially initialized module 'vaakeel_ai' (most likely due to a circular import) (/app/agents/vaakeel_ai/__init__.py)"}
