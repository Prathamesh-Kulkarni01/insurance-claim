from main import handler

event = {
    "job_id": "abc-123",
    "s3": {
        "bucket": "appicenter-dev-claims-bucket",
        "key": "appicenter/claim.pdf",
    },
}

if __name__ == "__main__":
    result = handler(event, None)
    print("Result:", result)
