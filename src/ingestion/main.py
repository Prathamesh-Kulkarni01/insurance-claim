import json
import logging
import os

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

textract_client = boto3.client("textract")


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


def handler(event, context):
    """Ingestion Lambda handler: extracts claim and policy text for coverage evaluation."""
    print(f"Ingestion Lambda received event: {json.dumps(event)}")
    logger.info("Ingestion Lambda received event: %s", json.dumps(event))

    contract_id = event["contract_id"]
    s3_info = event["s3"]
    bucket = s3_info.get("bucket") or os.environ.get("S3_BUCKET")
    claim_key = s3_info["key"]
    policy_key = f"policies/{contract_id}.pdf"

    claim_text = extract_text_from_s3(bucket, claim_key)
    policy_text = extract_text_from_s3(bucket, policy_key)

    result = {
        "contract_id": contract_id,
        "claim_text": claim_text,
        "policy_text": policy_text,
    }

    print(f"Ingestion Lambda completed for contract_id={contract_id}")
    logger.info("Ingestion Lambda completed for contract_id=%s", contract_id)

    return result
