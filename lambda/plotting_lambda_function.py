import os
import io
import time
import json
import boto3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from boto3.dynamodb.conditions import Key

BUCKET_NAME = os.environ.get("BUCKET_NAME")
DDB_TABLE_NAME = os.environ.get("DDB_TABLE_NAME")

def lambda_handler(event, context):
    if not BUCKET_NAME or not DDB_TABLE_NAME:
        raise RuntimeError("Missing env BUCKET_NAME or DDB_TABLE_NAME")

    dynamodb = boto3.resource("dynamodb")
    table = dynamodb.Table(DDB_TABLE_NAME)

    latest_resp = table.query(
        KeyConditionExpression=Key("bucket_name").eq(BUCKET_NAME),
        ScanIndexForward=False,
        Limit=1
    )
    latest_items = latest_resp.get("Items", [])
    latest_ts = latest_items[0]["timestamp"] if latest_items else int(time.time())

    window_seconds = 60
    start_time = latest_ts - window_seconds

    resp_recent = table.query(
        KeyConditionExpression=Key("bucket_name").eq(BUCKET_NAME) &
                               Key("timestamp").between(start_time, latest_ts)
    )
    recent_items = resp_recent.get("Items", [])
    recent_items.sort(key=lambda x: x["timestamp"])

    timestamps = [int(i["timestamp"]) for i in recent_items]
    sizes = [int(i.get("size_bytes", 0)) for i in recent_items]

    print("[plot] latest_ts:", latest_ts, "count:", len(recent_items))

    try:
        resp2 = table.query(
            KeyConditionExpression=Key("bucket_name").eq(BUCKET_NAME) &
                                   Key("timestamp").between(latest_ts - 600, latest_ts)
        )
        max_size = max((int(i.get("size_bytes", 0)) for i in resp2.get("Items", [])), default=0)
    except Exception as e:
        print("[plot] max query error:", repr(e))
        max_size = 0

    if len(timestamps) == 0:
        timestamps = [latest_ts - 1, latest_ts]
        sizes = [0, 0]
    elif len(timestamps) == 1:
        timestamps = [timestamps[0] - 1, timestamps[0]]
        sizes = [sizes[0], sizes[0]]

    plt.figure(figsize=(8, 6))
    plt.plot(timestamps, sizes, marker="o", linestyle="-", label="Recent Bucket Size (last 60s)")
    plt.axhline(y=max_size, linestyle="--", label=f"Max (10m): {max_size}")
    plt.xlabel("Timestamp (unix)")
    plt.ylabel("Size (bytes)")
    plt.title(f"Bucket: {BUCKET_NAME}")
    plt.legend()

    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    plt.close()
    buf.seek(0)

    s3 = boto3.client("s3")
    key = f"plots/plot-{int(time.time())}.png"
    s3.put_object(Bucket=BUCKET_NAME, Key=key, Body=buf.getvalue(), ContentType="image/png")

    return {"statusCode": 200, "body": json.dumps({"plot_key": key})}