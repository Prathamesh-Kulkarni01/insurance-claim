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
    "claims_text_chars": 572,
    "policy_text_chars": 805,
    "claims_text": (
        "Insurance Claim Form\n"
        "Customer ID: CUST-987654\n"
        "Policy Number: POL-123456\n"
        "Patient Name: Rajesh Kumar\n"
        "Age: 42\n"
        "Gender: Male\n"
        "Hospital Name: Apollo Hospitals, Bangalore\n"
        "Diagnosis: Gall Bladder Stones (Cholelithiasis)\n"
        "Procedure: Laparoscopic Cholecystectomy (Gall Bladder Removal)\n"
        "Date of Admission: 12-Feb-2026"
    ),
    "policy_text": (
        "Health Insurance Policy Document\n"
        "Policy Name: Comprehensive Health Shield Plan\n"
        "Policy Number: POL-123456\n"
        "Insured Name: Rajesh Kumar\n"
        "Coverage Amount: INR 10,00,000\n"
        "Policy Period: 01-Jan-2026 to 31-Dec-2026\n"
        "Coverage Details:\n"
        "- In-patient hospitalization expenses\n"
        "- Pre and post hospitalization (30/60 days)"
    ),
}

if __name__ == "__main__":
    result = handler(event, None)
    print("Result:", result)
