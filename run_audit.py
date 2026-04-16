import anthropic
import json
import os
import subprocess
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv(override=True)

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


# --- AUTO-VERSIONING ---
def get_next_version() -> int:
    version_file = "audit_output/.version"
    if os.path.exists(version_file):
        with open(version_file, "r") as f:
            version = int(f.read().strip()) + 1
    else:
        version = 1
    with open(version_file, "w") as f:
        f.write(str(version))
    return version


def build_audit_prompt(specimen_a: dict, specimen_b: dict, version: int) -> str:
    timestamp = datetime.now(timezone.utc).isoformat()
    return f"""
You are the research co-author for GasMan (Gaston Dana), an independent AI forensic researcher and top-750 Kaggle contributor.
Your job is to generate a complete Jupyter notebook (.ipynb JSON) for a GasMan-style multimodal forensic observation.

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
  // GASMAN OBSERVATIONAL-AUDIT v{version} // [MODEL_A] vs [MODEL_B]
  SYSTEM: ONLINE • DATA_STREAM: ACTIVE • AUDIT_MODE: ENABLED
  TIMESTAMP: {timestamp}
  VERSION: v{version}
  // CLASSIFIED MULTIMODAL STRESS TEST // EVALUATING AI VIDEO GENERATION PROTOCOLS //

CELL 2: markdown
  // SECTION_001 // SPECIMEN REGISTRY
  Table: Model Name | Provider | Prompt | Duration | Resolution | File Size

CELL 3: code
  - Load both specimen dicts
  - Print [LOG] lines for each field
  - Print [LOG] SPECIMENS_LOADED: 2
  - Print [LOG] VERSION: v{version}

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
  - Title: "AUDIT MATRIX v{version} // [MODEL_A] vs [MODEL_B]"
  - Save as audit_chart_v{version}.png

CELL 7: code
  ANOMALY DETECTION — statistical analysis:
  - Compute delta between Model A and Model B for each axis
  - Flag any axis where delta > 20 as [ANOMALY_DETECTED]
  - Compute mean and std across both specimens
  - Print [LOG] STATISTICAL_SUMMARY with mean, std, max_delta
  - Print [LOG] ANOMALY_COUNT: N_DETECTED

CELL 8: markdown
  // SECTION_003 // ANOMALY REPORT
  - Written forensic analysis of what failed, what held, what's notable
  - [LOG] callouts for key findings
  - Reference statistical findings from CELL 7
  - End with: [LOG] ANOMALY_COUNT: [N]_DETECTED

CELL 9: markdown
  // SECTION_004 // VERDICT
  One paragraph. Clinical. State which model won and exactly why.
  No hedging. This is a verdict, not an opinion.

CELL 10: markdown
  // SECTION_005 // END_TRANSMISSION
  // INDEPENDENT RESEARCH INITIATIVE //
  INDEPENDENT POWERHOUSE
  GasMan — Top 750 Kaggle
  VERSION: v{version}
  TIMESTAMP: {timestamp}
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


def generate_notebook(specimen_a: dict, specimen_b: dict, version: int) -> dict:
    print("[LOG] CALLING_CLAUDE: notebook generation initiated...")

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=8192,
        messages=[{"role": "user", "content": build_audit_prompt(specimen_a, specimen_b, version)}]
    )

    raw = message.content[0].text.strip()

    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
        raw = raw.rsplit("```", 1)[0].strip()

    print("[LOG] CLAUDE_RESPONSE: received")
    return json.loads(raw)


# --- MAIN ---
if __name__ == "__main__":
    specimen_a = {
        "model": "Sora",
        "provider": "OpenAI",
        "prompt": "Solar icicles forming in zero gravity",
        "duration": "5s",
        "resolution": "1080p",
        "file_size": "12MB",
        "coherence": 82,
        "physics": 74,
        "artifacts": "MEDIUM"
    }

    specimen_b = {
        "model": "Runway Gen-3",
        "provider": "Runway",
        "prompt": "Solar icicles forming in zero gravity",
        "duration": "5s",
        "resolution": "1080p",
        "file_size": "9MB",
        "coherence": 91,
        "physics": 88,
        "artifacts": "LOW"
    }

    version = get_next_version()
    print(f"[LOG] VERSION: v{version}")

    nb = generate_notebook(specimen_a, specimen_b, version)

    os.makedirs("audit_output", exist_ok=True)
    nb_path = "audit_output/gasman_audit.ipynb"

    with open(nb_path, "w") as f:
        json.dump(nb, f, indent=2)
    print(f"[LOG] NOTEBOOK_WRITTEN: {nb_path}")

    meta = {
        "id": "gastondana/gasman-observational-audit",
        "title": "gasman-observational-audit",
        "code_file": "gasman_audit.ipynb",
        "language": "python",
        "kernel_type": "notebook",
        "is_private": True,
        "enable_gpu": False,
        "enable_tpu": False,
        "enable_internet": True,
        "dataset_sources": ["gastondana/solar-icicles-multimodal-v1"],
        "competition_sources": [],
        "kernel_sources": [],
        "model_sources": []
    }

    with open("audit_output/kernel-metadata.json", "w") as f:
        json.dump(meta, f, indent=2)
    print("[LOG] METADATA_WRITTEN")

    print("[LOG] PUSHING_TO_KAGGLE...")
    result = subprocess.run(
        ["kaggle", "kernels", "push", "-p", "audit_output"],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        print(f"[LOG] PUSH_SUCCESS: v{version}")
        print("[LOG] VIEW: https://www.kaggle.com/code/gastondana/gasman-observational-audit")
    else:
        print(f"[LOG] PUSH_ERROR:")
        print(f"STDOUT: {result.stdout}")
        print(f"STDERR: {result.stderr}")