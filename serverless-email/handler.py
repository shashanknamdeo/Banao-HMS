import json
import sys
import datetime


def log(msg):
    sys.stderr.write(msg + "\n")
    sys.stderr.flush()


def send_email(event, context):
    try:
        body = json.loads(event.get('body', '{}'))
    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "body": json.dumps({"message": "Invalid JSON body"})
        }

    recipient = body.get('to')
    subject = body.get('subject')
    template = body.get('template')
    ctx = body.get('context', {})

    log(f"[EMAIL SERVICE] -------------------------")
    log(f"[EMAIL SERVICE] Recipient : {recipient}")
    log(f"[EMAIL SERVICE] Subject   : {subject}")
    log(f"[EMAIL SERVICE] Template  : {template}")
    log(f"[EMAIL SERVICE] Context   : {json.dumps(ctx)}")
    log(f"[EMAIL SERVICE] -------------------------")

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "success": True,
            "message": f"Python Email simulation successful for {recipient}",
            "timestamp": datetime.datetime.now().isoformat()
        })
    }

