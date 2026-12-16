import json
import logging
import os

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3_client = boto3.client("s3")
sfn_client = boto3.client("stepfunctions")

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Content-Type": "application/json",
}


def _response(status_code: int, body: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(body),
    }


def handler(event, context):
    """API Lambda: generates S3 presigned upload URLs and checks Step Functions status."""
    method = event.get("requestContext", {}).get("http", {}).get("method", "GET")
    if method == "OPTIONS":
        return _response(200, {"ok": True})

    params = event.get("queryStringParameters") or {}
    action = params.get("action", "latest-execution")
    bucket = os.environ["S3_BUCKET"]
    state_machine_arn = os.environ["STATE_MACHINE_ARN"]

    if action == "upload-url":
        filename = params.get("filename", "claim.pdf")
        folder = params.get("folder", "appicenter").strip("/")
        key = f"{folder}/{filename}" if folder else filename

        url = s3_client.generate_presigned_url(
            "put_object",
            Params={"Bucket": bucket, "Key": key, "ContentType": "application/pdf"},
            ExpiresIn=300,
        )
        return _response(200, {"uploadUrl": url, "bucket": bucket, "key": key})

    if action == "latest-execution":
        execs = sfn_client.list_executions(
            stateMachineArn=state_machine_arn,
            maxResults=1,
        ).get("executions", [])
        if not execs:
            return _response(200, {"status": "NONE"})

        latest = sfn_client.describe_execution(executionArn=execs[0]["executionArn"])
        output = json.loads(latest["output"]) if "output" in latest else None
        return _response(200, {
            "executionArn": latest["executionArn"],
            "status": latest["status"],
            "output": output,
        })

    return _response(400, {"error": f"Unknown action: {action}"})
