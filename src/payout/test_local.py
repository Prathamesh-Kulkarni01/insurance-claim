import os
from pathlib import Path

env_path = Path(__file__).resolve().parents[2] / ".env"
if env_path.exists():
    for line in env_path.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

from main import handler

event = {
    "job_id": "e0da8f55-6300-49d8-8bbc-d93ed0412bb7",
    "policy_number": "POL-123456",
    "covered": "yes",
    "base_procedure_covered": "yes",
    "consumables_covered": "yes",
    "copay_from_insured_percentage": 0,
    "receipt_text": (
        "Apollo Hospitals, Bangalore\n"
        "Receipt No: RCP-9988\n"
        "Patient: Rajesh Kumar\n"
        "Base Procedure (Laparoscopic Cholecystectomy): INR 45,000\n"
        "Consumables & Surgical Supplies: INR 8,500\n"
        "Total Amount Paid: INR 53,500"
    ),
}

if __name__ == "__main__":
    result = handler(event, None)
    print("Result:", result)
