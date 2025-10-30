import os
import time
import json
import boto3

BUCKET_NAME = os.environ.get("BUCKET_NAME")
DDB_TABLE_NAME = os.environ.get("DDB_TABLE_NAME")

def lambda_handler(event, context):
    if not BUCKET_NAME or not DDB_TABLE_NAME:
        raise RuntimeError("Missing env BUCKET_NAME or DDB_TABLE_NAME")

    s3 = boto3.client("s3")
    dynamodb = boto3.resource("dynamodb")
    table = dynamodb.Table(DDB_TABLE_NAME)

    total_size = 0
    total_objects = 0

    paginator = s3.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=BUCKET_NAME):
        for obj in page.get("Contents", []):
            total_objects += 1
            total_size += int(obj.get("Size", 0))

    timestamp = int(time.time())
    item = {
        "bucket_name": BUCKET_NAME,
        "timestamp": timestamp,
        "size_bytes": total_size,
        "total_objects": total_objects,
    }
    table.put_item(Item=item)

    print(f"[size] {total_objects} objs, {total_size} bytes @ {timestamp}")

    return {
        "statusCode": 200,
        "body": json.dumps(
            f"Recorded {total_objects} objects ({total_size} bytes) for {BUCKET_NAME} at {timestamp}"
        ),
    }