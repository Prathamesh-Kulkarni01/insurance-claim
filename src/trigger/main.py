import json
import logging
import os
import urllib.parse
import uuid

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

sfn_client = boto3.client("stepfunctions")


def handler(event, context):
    """Trigger Lambda: starts Step Functions workflow when a file is uploaded to S3."""
    print(f"Trigger Lambda received event: {json.dumps(event)}")
    logger.info("Trigger Lambda received event: %s", json.dumps(event))

    state_machine_arn = os.environ["STATE_MACHINE_ARN"]
    executions = []

    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        job_id = str(uuid.uuid4())

        sfn_input = {
            "job_id": job_id,
            "s3": {
                "bucket": bucket,
                "key": key,
            },
        }

        resp = sfn_client.start_execution(
            stateMachineArn=state_machine_arn,
            input=json.dumps(sfn_input),
        )
        executions.append(resp["executionArn"])
        print(f"Started Step Functions execution {resp['executionArn']} for s3://{bucket}/{key}")
        logger.info("Started Step Functions execution %s for s3://%s/%s", resp["executionArn"], bucket, key)

    return {
        "statusCode": 200,
        "executions": executions,
    }
