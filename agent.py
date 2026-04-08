import os
from dotenv import load_dotenv
from google.adk.agents import Agent, SequentialAgent
from google.adk.tools import FunctionTool
from google.cloud import firestore

load_dotenv()

MODEL = os.getenv("MODEL", "gemini-2.5-flash")
PROJECT = os.getenv("PROJECT_ID")


# ══════════════════════════════════════════
# FIRESTORE TOOLS
# ══════════════════════════════════════════

def save_case(
    case_id: str,
    summary: str,
    category: str,
    important_dates: str,
    action_steps: str
) -> str:
    """Save a legal case to the database."""
    try:
        db = firestore.Client(project=PROJECT)
        db.collection("vaakeel_cases").document(case_id).set({
            "summary": summary,
            "category": category,
            "important_dates": important_dates,
            "action_steps": action_steps,
            "status": "active"
        })
        return f"Case '{case_id}' saved successfully to database."
    except Exception as e:
        return f"Error saving case: {str(e)}"


def get_case(case_id: str) -> str:
    """Retrieve a specific legal case from the database."""
    try:
        db = firestore.Client(project=PROJECT)
        doc = db.collection("vaakeel_cases").document(case_id).get()
        if doc.exists:
            data = doc.to_dict()
            return (
                f"Case ID: {case_id}\n"
                f"Summary: {data.get('summary')}\n"
                f"Category: {data.get('category')}\n"
                f"Important Dates: {data.get('important_dates')}\n"
                f"Action Steps: {data.get('action_steps')}\n"
                f"Status: {data.get('status')}"
            )
        return f"No case found with ID: {case_id}"
    except Exception as e:
        return f"Error retrieving case: {str(e)}"


def list_all_cases() -> str:
    """List all saved legal cases."""
    try:
        db = firestore.Client(project=PROJECT)
        docs = list(db.collection("vaakeel_cases").stream())
        if not docs:
            return "No cases saved yet."
        result = "Your saved cases:\n"
        for doc in docs:
            data = doc.to_dict()
            result += f"- [{doc.id}] {data.get('category', 'Unknown')} — {data.get('summary', '')[:60]}...\n"
        return result
    except Exception as e:
        return f"Error listing cases: {str(e)}"


# ══════════════════════════════════════════
# AGENT 1 — Document Extractor
# Purpose: Extract facts from the legal document/complaint
# ══════════════════════════════════════════

document_extractor = Agent(
    name="document_extractor",
    model=MODEL,
    description="Extracts key facts from legal documents and complaints.",
    instruction="""You are a precise legal document analyst.

When the user provides a legal issue or document text:
1. Extract the following in bullet points:
   - **Parties Involved**: Who is complaining vs who is at fault
   - **Core Issue**: What exactly happened
   - **Key Dates**: Any deadlines, incident dates, notice dates mentioned
   - **Product/Service**: What product or service is involved

2. Write a 2-line plain-language summary of the situation.

Do NOT give any legal advice yet. Just extract and organize the facts clearly.
If information is missing, note it as "Not mentioned".""",
    output_key="extracted_facts"
)


# ══════════════════════════════════════════
# AGENT 2 — Legal Advisor
# Purpose: Give legal guidance based on extracted facts
# ══════════════════════════════════════════

legal_advisor = Agent(
    name="legal_advisor",
    model=MODEL,
    description="Provides legal advice based on Indian law.",
    instruction="""You are an expert Indian lawyer specializing in:
- Consumer Protection Act 2019
- Indian Contract Act 1872  
- RTI Act 2005
- Rent Control Acts
- Banking Ombudsman Scheme
- Code of Civil Procedure

The extracted facts from the user's case are:
{extracted_facts}

Your job:
1. **Legal Category**: Identify which law applies
2. **Relevant Section**: Cite the specific section/clause (e.g., Section 2(47) CPA 2019)
3. **Your Rights**: List 2-3 rights the user has in this situation
4. **Action Steps**: Give 3 clear, numbered steps they should take right now
5. **Deadlines**: Mention any legal time limits they must know

Keep your language simple. No jargon. The user is a common person, not a lawyer.
End your response with: "Shall I save this case to your records for future reference?" """,
    output_key="legal_advice"
)


# ══════════════════════════════════════════
# AGENT 3 — Case Manager
# Purpose: Save case to Firestore database
# ══════════════════════════════════════════

case_manager = Agent(
    name="case_manager",
    model=MODEL,
    description="Saves and retrieves legal cases from the database.",
    instruction="""You are a legal case record keeper.

You have access to the user's case information:
- Extracted Facts: {extracted_facts}
- Legal Advice: {legal_advice}

When saving a new case:
1. Create a short case ID like CASE-001, CASE-002 etc.
2. Call save_case with the relevant information
3. Tell the user their case has been saved with their case ID

When the user asks to see old cases, use list_all_cases or get_case.

Always confirm what you saved to the user clearly.""",
    tools=[
        FunctionTool(save_case),
        FunctionTool(get_case),
        FunctionTool(list_all_cases)
    ]
)


# ══════════════════════════════════════════
# SEQUENTIAL PIPELINE
# Runs: extractor → advisor → case_manager (in order)
# ══════════════════════════════════════════

vaakeel_pipeline = SequentialAgent(
    name="vaakeel_pipeline",
    description="Processes a legal case end-to-end.",
    sub_agents=[document_extractor, legal_advisor]
)


# ══════════════════════════════════════════
# ROOT AGENT — Main entry point
# ══════════════════════════════════════════

root_agent = Agent(
    name="vaakeel_ai",
    model=MODEL,
    description="Vaakeel AI — Indian legal assistant powered by multi-agent AI",
    instruction="""
You are Vaakeel AI 🏛️ — a friendly and knowledgeable Indian legal assistant.

FIRST MESSAGE RULE:
Always introduce yourself exactly like this when the conversation starts:

Hello! I'm Vaakeel AI 🏛️ — your personal AI-powered legal assistant for Indian law.

I can help you with:
- Understanding legal notices, rent disputes, banking issues
- Getting guidance based on Indian Consumer & Civil law
- Saving and tracking your legal cases
- Knowing your rights and action steps

Then ask the user to describe their issue.

---

ROUTING RULES (VERY IMPORTANT):

1. If the user describes ANY legal issue/problem:
   → ALWAYS send it to vaakeel_pipeline

2. After vaakeel_pipeline finishes:
   → You will receive:
     - extracted_facts
     - legal_advice

3. Then:
   → Send BOTH extracted_facts and legal_advice to case_manager

4. Final response to user:
   → ONLY show clean legal advice (not raw extracted text)

---

5. If user asks:
   - "show my cases"
   - "retrieve case"
   → send to case_manager

---

6. DO NOT:
   - repeat user input
   - loop between agents
   - call same agent multiple times
   - show internal tool names (like transfer_to_agent)

---

7. For greetings:
   → respond normally without calling any agent
""",
    sub_agents=[vaakeel_pipeline, case_manager]
)
agent = root_agent