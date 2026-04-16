from flask import Flask, request, jsonify
from flask_cors import CORS
from run_audit import generate_notebook, get_next_version
import os
import json
import subprocess
from dotenv import load_dotenv

load_dotenv(override=True)

app = Flask(__name__)
CORS(app)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "FORGE_ONLINE"})


@app.route("/run-observation", methods=["POST"])
def run_observation():
    try:
        body = request.get_json()

        specimen_a = body.get("specimen_a")
        specimen_b = body.get("specimen_b")

        if not specimen_a or not specimen_b:
            return jsonify({"error": "specimen_a and specimen_b are required"}), 400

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
            kaggle_url = "https://www.kaggle.com/code/gastondana/gasman-observational-audit"
        else:
            print(f"[LOG] PUSH_ERROR: {result.stderr}")
            kaggle_url = None

        return jsonify({
            "version": f"v{version}",
            "status": "FORGE_COMPLETE" if result.returncode == 0 else "PUSH_FAILED",
            "kaggle_url": kaggle_url,
            "cost_usd": None
        })

    except Exception as e:
        print(f"[ERROR] {str(e)}")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
