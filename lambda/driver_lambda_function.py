import os
import time
import json
import boto3

BUCKET_NAME = os.environ.get("BUCKET_NAME")
PLOTTING_FN_NAME = os.environ.get("PLOTTING_FN_NAME")

def lambda_handler(event, context):
    if not BUCKET_NAME:
        raise RuntimeError("Missing env BUCKET_NAME")
    if not PLOTTING_FN_NAME:
        raise RuntimeError("Missing env PLOTTING_FN_NAME")

    s3 = boto3.client("s3")

    # Step 1: create assignment1.txt
    content1 = "Empty Assignment 1"
    s3.put_object(Bucket=BUCKET_NAME, Key="assignment1.txt", Body=content1.encode("utf-8"))
    print(f"[driver] Created assignment1.txt -> '{content1}'")
    time.sleep(1)

    # Step 2: update assignment1.txt
    content2 = "Empty Assignment 2222222222"
    s3.put_object(Bucket=BUCKET_NAME, Key="assignment1.txt", Body=content2.encode("utf-8"))
    print(f"[driver] Updated assignment1.txt -> '{content2}'")
    time.sleep(1)

    # Step 3: delete assignment1.txt
    s3.delete_object(Bucket=BUCKET_NAME, Key="assignment1.txt")
    print("[driver] Deleted assignment1.txt")
    time.sleep(1)

    # Step 4: create assignment2.txt
    content3 = "33"
    s3.put_object(Bucket=BUCKET_NAME, Key="assignment2.txt", Body=content3.encode("utf-8"))
    print(f"[driver] Created assignment2.txt -> '{content3}'")

    lambda_client = boto3.client("lambda")
    resp = lambda_client.invoke(
        FunctionName=PLOTTING_FN_NAME,
        InvocationType="RequestResponse",
        Payload=json.dumps({"source": "driver"}).encode("utf-8"),
    )
    status = resp.get("StatusCode")
    payload = resp.get("Payload")
    print("[driver] plotting invoke status:", status)
    if payload:
        print("[driver] plotting payload:", payload.read().decode("utf-8"))

    return {
        "statusCode": 200,
        "body": json.dumps("Driver lambda executed successfully.")
    }