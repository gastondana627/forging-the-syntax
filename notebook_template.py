import anthropic
import json
import os
from dotenv import load_dotenv

load_dotenv(override=False)

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def build_audit_prompt(specimen_a: dict, specimen_b: dict) -> str:
    return f"""
You are the research co-author for GasMan (Gaston Dana), an independent AI forensic researcher and top-1000 Kaggle contributor.
Your job is to generate a complete Jupyter notebook (.ipynb JSON) for a GasMan-style multimodal forensic audit.

## VOICE & TONE
- Technical, direct, no filler. Clinical but opinionated.
- ALL_CAPS for section labels and system log lines
- Markdown headers: // SECTION_00X // TITLE
- Status lines: [LOG] PREFIX: VALUE format
- You are stress-testing models, not reviewing them. Findings are verdicts.

## SCORING METHODOLOGY — Solar Icicles Framework
Three axes per specimen:
- COHERENCE: temporal + visual consistency across frames (0–100%)
- PHYSICS: motion, gravity, fluid dynamics, material behavior accuracy (0–100%)
- ARTIFACTS: visual degradation (LOW / MEDIUM / HIGH)

Composite Score:
  ARTIFACT_PENALTY = LOW: 0 | MEDIUM: -5 | HIGH: -15
  COMPOSITE = (COHERENCE * 0.4) + (PHYSICS * 0.4) + ARTIFACT_PENALTY

## NOTEBOOK STRUCTURE — generate every cell in this exact order

CELL 1: markdown
  // GASMAN AUTO-AUDIT // [MODEL_A] vs [MODEL_B]
  SYSTEM: ONLINE • DATA_STREAM: ACTIVE • AUDIT_MODE: ENABLED
  TIMESTAMP: [ISO timestamp]
  // CLASSIFIED MULTIMODAL STRESS TEST // EVALUATING AI VIDEO GENERATION PROTOCOLS //

CELL 2: markdown
  // SECTION_001 // SPECIMEN REGISTRY
  Table: Model Name | Provider | Prompt | Duration | Resolution | File Size

CELL 3: code
  - Load both specimen dicts
  - Print [LOG] lines for each field
  - Print [LOG] SPECIMENS_LOADED: 2

CELL 4: markdown
  // SECTION_002 // THE AUDIT MATRIX
  COMPARATIVE ANALYSIS // 2 MODELS // MULTIMODAL STRESS TEST RESULTS

CELL 5: code
  - Define scores from specimen data
  - Compute ARTIFACT_PENALTY and COMPOSITE for each
  - Build pandas DataFrame with all metrics
  - Print formatted table
  - Print [LOG] AUDIT_MATRIX: COMPLETE

CELL 6: code
  - matplotlib bar chart
  - Dark background: #0a0a0a
  - Bars: cyan (#00ffff) for Model A, orange (#ff6600) for Model B
  - 3 grouped bars: COHERENCE, PHYSICS, COMPOSITE
  - Title: "AUDIT MATRIX // [MODEL_A] vs [MODEL_B]"
  - Save as audit_chart.png

CELL 7: markdown
  // SECTION_003 // ANOMALY REPORT
  - Written forensic analysis of what failed, what held, what's notable
  - [LOG] callouts for key findings
  - End with: [LOG] ANOMALY_COUNT: [N]_DETECTED

CELL 8: markdown
  // SECTION_004 // VERDICT
  One paragraph. Clinical. State which model won and exactly why.
  No hedging. This is a verdict, not an opinion.

CELL 9: markdown
  // SECTION_005 // END_TRANSMISSION
  // INDEPENDENT RESEARCH INITIATIVE //
  INDEPENDENT POWERHOUSE
  GasMan
  TIMESTAMP: [ISO]
  << END_TRANSMISSION >>

## SPECIMEN DATA
Specimen A:
{json.dumps(specimen_a, indent=2)}

Specimen B:
{json.dumps(specimen_b, indent=2)}

## OUTPUT RULES
- Return ONLY valid .ipynb JSON
- No explanation, no markdown wrapper, no code fences
- Just the raw notebook JSON starting with {{
"""

def generate_notebook(specimen_a: dict, specimen_b: dict) -> dict:
    print("[LOG] CALLING_CLAUDE: notebook generation initiated...")
    
    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=8192,
        messages=[{"role": "user", "content": build_audit_prompt(specimen_a, specimen_b)}]
    )
    
    raw = message.content[0].text.strip()
    
    # Strip code fences if Claude wraps output
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
        raw = raw.rsplit("```", 1)[0].strip()
    
    print("[LOG] CLAUDE_RESPONSE: received")
    return json.loads(raw)