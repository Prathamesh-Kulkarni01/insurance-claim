import json
import logging
import os
import urllib.request

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

bedrock_client = boto3.client("bedrock-runtime")
MODEL_ID = os.environ.get("BEDROCK_MODEL_ID", "us.amazon.nova-lite-v1:0")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")


def _build_prompt(receipt_text: str) -> str:
    return f"""You are an insurance claims payout calculator.
Read the following hospital/medical receipt text and extract the amounts paid.

Receipt Text:
{receipt_text}

Respond in JSON with exactly these three numeric keys (use 0 if an amount is not found):
- "base_procedure_amount_paid": number
- "consumables_amount_paid": number
- "total_amount_paid": number
"""


def _call_gemini(prompt: str, api_key: str) -> str:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={api_key}"
    )
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.0,
            "maxOutputTokens": 1000,
            "responseMimeType": "application/json",
        },
    }).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    return data["candidates"][0]["content"]["parts"][0]["text"].strip()


def _call_bedrock(prompt: str) -> str:
    response = bedrock_client.converse(
        modelId=MODEL_ID,
        messages=[{"role": "user", "content": [{"text": prompt}]}],
        inferenceConfig={"maxTokens": 300, "temperature": 0.0},
    )
    return response["output"]["message"]["content"][0]["text"].strip()


def calculate_payout(receipt_text: str) -> dict:
    """Extract base procedure, consumables, and total amounts paid from receipt text."""
    prompt = _build_prompt(receipt_text)
    gemini_api_key = os.environ.get("GEMINI_API_KEY")

    if gemini_api_key:
        print(f"Calculating payout with Gemini model: {GEMINI_MODEL}")
        logger.info("Calculating payout with Gemini model: %s", GEMINI_MODEL)
        raw_text = _call_gemini(prompt, gemini_api_key)
    else:
        print(f"Calculating payout with Bedrock model: {MODEL_ID}")
        logger.info("Calculating payout with Bedrock model: %s", MODEL_ID)
        raw_text = _call_bedrock(prompt)

    print(f"LLM raw response: {raw_text}")
    logger.info("LLM raw response: %s", raw_text)

    cleaned = raw_text
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").removeprefix("json").strip()

    try:
        parsed = json.loads(cleaned)
        base_amount = parsed.get("base_procedure_amount_paid", 0)
        consumables_amount = parsed.get("consumables_amount_paid", 0)
        total_amount = parsed.get("total_amount_paid", 0)
    except json.JSONDecodeError:
        base_amount = 0
        consumables_amount = 0
        total_amount = 0

    return {
        "base_procedure_amount_paid": base_amount,
        "consumables_amount_paid": consumables_amount,
        "total_amount_paid": total_amount,
    }


def handler(event, context):
    """Payout Lambda handler: extracts paid amounts from receipt text."""
    print(f"Payout Lambda received event: {json.dumps(event)}")
    logger.info("Payout Lambda received event: %s", json.dumps(event))

    job_id = event.get("job_id", "")
    policy_number = event.get("policy_number", "")
    receipt_text = event.get("receipt_text", "")

    amounts = calculate_payout(receipt_text)

    result = {
        "job_id": job_id,
        "policy_number": policy_number,
        "base_procedure_amount_paid": amounts["base_procedure_amount_paid"],
        "consumables_amount_paid": amounts["consumables_amount_paid"],
        "total_amount_paid": amounts["total_amount_paid"],
    }

    print(f"Payout Lambda completed for job_id={job_id}, total={result['total_amount_paid']}")
    logger.info("Payout Lambda completed for job_id=%s, total=%s", job_id, result["total_amount_paid"])

    return result
