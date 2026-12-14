import json
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event, context):
    logger.info("Coverage Lambda event: %s", json.dumps(event))
    return {
        "statusCode": 200,
        "coverage": "yes",
        "body": event,
    }
