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


def _build_prompt(claims_text: str, policy_text: str) -> str:
    return f"""You are an insurance claims underwriter.
Evaluate the following insurance claim against the policy document.

Check:
1. Whether the policy is active on the claim/admission date(s) (compare dates carefully against the Policy Period).
2. Whether the diagnosis, procedure, and expenses are covered under the policy's coverage rules and limits.

Policy Document:
{policy_text}

Claim Document:
{claims_text}

Respond in JSON with exactly these keys:
- "covered": "yes" or "no"
- "base_procedure_covered": "yes" or "no"
- "consumables_covered": "yes" or "no"
- "copay_from_insured_percentage": number (e.g., 0, 10, 20; default 0 if not specified)
- "summary": A concise text summary explaining whether the claim can be reimbursed, including date verification and policy rule checks.
"""


def _call_gemini(prompt: str, api_key: str) -> str:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={api_key}"
    )
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.0, "maxOutputTokens": 500},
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
        inferenceConfig={"maxTokens": 500, "temperature": 0.0},
    )
    return response["output"]["message"]["content"][0]["text"].strip()


def evaluate_coverage(claims_text: str, policy_text: str) -> dict:
    """Evaluate claim coverage against policy rules and dates using Gemini or Bedrock."""
    prompt = _build_prompt(claims_text, policy_text)
    gemini_api_key = os.environ.get("GEMINI_API_KEY")

    if gemini_api_key:
        print(f"Evaluating coverage with Gemini model: {GEMINI_MODEL}")
        logger.info("Evaluating coverage with Gemini model: %s", GEMINI_MODEL)
        raw_text = _call_gemini(prompt, gemini_api_key)
    else:
        print(f"Evaluating coverage with Bedrock model: {MODEL_ID}")
        logger.info("Evaluating coverage with Bedrock model: %s", MODEL_ID)
        raw_text = _call_bedrock(prompt)

    print(f"LLM raw response: {raw_text}")
    logger.info("LLM raw response: %s", raw_text)

    cleaned = raw_text
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").removeprefix("json").strip()

    try:
        parsed = json.loads(cleaned)
        covered = str(parsed.get("covered", "no")).lower()
        base_procedure_covered = str(parsed.get("base_procedure_covered", "no")).lower()
        consumables_covered = str(parsed.get("consumables_covered", "no")).lower()
        copay_from_insured_percentage = parsed.get("copay_from_insured_percentage", 0)
        summary = parsed.get("summary", raw_text)
    except json.JSONDecodeError:
        covered = "yes" if '"covered": "yes"' in raw_text.lower() else "no"
        base_procedure_covered = "no"
        consumables_covered = "no"
        copay_from_insured_percentage = 0
        summary = raw_text

    return {
        "covered": covered,
        "base_procedure_covered": base_procedure_covered,
        "consumables_covered": consumables_covered,
        "copay_from_insured_percentage": copay_from_insured_percentage,
        "summary": summary,
    }


def handler(event, context):
    """Coverage Lambda handler: evaluates claim coverage."""
    print(f"Coverage Lambda received event: {json.dumps(event)}")
    logger.info("Coverage Lambda received event: %s", json.dumps(event))

    job_id = event.get("job_id", "")
    policy_number = event.get("policy_number", "")
    claims_text = event.get("claims_text") or event.get("claim_text", "")
    policy_text = event.get("policy_text", "")

    evaluation = evaluate_coverage(claims_text, policy_text)

    result = {
        "job_id": job_id,
        "policy_number": policy_number,
        "covered": evaluation["covered"],
        "base_procedure_covered": evaluation["base_procedure_covered"],
        "consumables_covered": evaluation["consumables_covered"],
        "copay_from_insured_percentage": evaluation["copay_from_insured_percentage"],
        "summary": evaluation["summary"],
        "receipt_text": event.get("receipt_text", ""),
    }

    print(f"Coverage Lambda completed for job_id={job_id}, covered={result['covered']}")
    logger.info("Coverage Lambda completed for job_id=%s, covered=%s", job_id, result["covered"])

    return result
