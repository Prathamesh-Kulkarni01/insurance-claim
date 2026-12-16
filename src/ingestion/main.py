import json
import logging
import os
import re

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

textract_client = boto3.client("textract")
s3_client = boto3.client("s3")


def extract_text_from_s3(bucket: str, key: str) -> str:
    """Extract text from a document in S3 using Amazon Textract."""
    print(f"Extracting text from s3://{bucket}/{key}")
    logger.info("Extracting text from s3://%s/%s", bucket, key)

    response = textract_client.detect_document_text(
        Document={
            "S3Object": {
                "Bucket": bucket,
                "Name": key,
            }
        }
    )

    lines = [
        block["Text"]
        for block in response.get("Blocks", [])
        if block.get("BlockType") == "LINE"
    ]
    extracted_text = "\n".join(lines)

    print(f"Extracted {len(lines)} lines from s3://{bucket}/{key}")
    logger.info("Extracted %d lines from s3://%s/%s", len(lines), bucket, key)

    return extracted_text


def extract_policy_number(claim_text: str) -> str:
    """Extract the policy number from the claim document text."""
    print("Extracting policy number from claim text")
    logger.info("Extracting policy number from claim text")

    match = re.search(
        r"Policy\s*(?:Number|No|ID|#)?\s*[:\-]?\s*([A-Za-z0-9\-]+)",
        claim_text,
        re.IGNORECASE,
    )
    if not match:
        raise ValueError("Policy number not found in claim document")

    policy_number = match.group(1).strip()
    print(f"Found policy number: {policy_number}")
    logger.info("Found policy number: %s", policy_number)

    return policy_number


def handler(event, context):
    """Ingestion Lambda handler: extracts claim and policy text for coverage evaluation."""
    print(f"Ingestion Lambda received event: {json.dumps(event)}")
    logger.info("Ingestion Lambda received event: %s", json.dumps(event))

    job_id = event.get("job_id", "")
    s3_info = event["s3"]
    bucket = s3_info.get("bucket") or os.environ.get("S3_BUCKET")
    claim_key = s3_info["key"]

    claim_text = extract_text_from_s3(bucket, claim_key)
    policy_number = extract_policy_number(claim_text)

    prefix = claim_key.rsplit("/", 1)[0] if "/" in claim_key else ""
    policy_key = f"{prefix}/{policy_number}.pdf" if prefix else f"{policy_number}.pdf"

    policy_text = extract_text_from_s3(bucket, policy_key)

    list_prefix = f"{prefix}/" if prefix else ""
    objects = s3_client.list_objects_v2(Bucket=bucket, Prefix=list_prefix).get("Contents", [])
    receipt_key = next(
        (obj["Key"] for obj in objects if "receipt" in obj["Key"].lower()),
        None,
    )
    receipt_text = extract_text_from_s3(bucket, receipt_key) if receipt_key else ""

    result = {
        "job_id": job_id,
        "policy_number": policy_number,
        "claim_text": claim_text,
        "policy_text": policy_text,
        "receipt_text": receipt_text,
    }

    print(f"Ingestion Lambda completed for job_id={job_id}, policy_number={policy_number}")
    logger.info("Ingestion Lambda completed for job_id=%s, policy_number=%s", job_id, policy_number)

    return result
