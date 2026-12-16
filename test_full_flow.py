import importlib.util
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
env_path = ROOT / ".env"
if env_path.exists():
    for line in env_path.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def load_handler(rel_path: str):
    spec = importlib.util.spec_from_file_location("mod", ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.handler


ingestion_handler = load_handler("src/ingestion/main.py")
coverage_handler = load_handler("src/coverage/main.py")
payout_handler = load_handler("src/payout/main.py")

if __name__ == "__main__":
    initial_event = {
        "job_id": "abc-123",
        "s3": {
            "bucket": "appicenter-dev-claims-bucket",
            "key": "appicenter/claim.pdf",
        },
    }

    print("=== 1. INGESTION ===")
    ingestion_out = ingestion_handler(initial_event, None)
    print("Ingestion Output:", ingestion_out)

    print("\n=== 2. COVERAGE ===")
    coverage_out = coverage_handler(ingestion_out, None)
    print("Coverage Output:", coverage_out)

    print("\n=== 3. PAYOUT ===")
    payout_out = payout_handler(coverage_out, None)
    print("Payout Output:", payout_out)
