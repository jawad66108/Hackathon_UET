import json
import os
import urllib.request

def lambda_handler(event, context):
    # Works for both a console test and a web request
    body = event.get("body", event)
    if isinstance(body, str):
        body = json.loads(body)
    text = body.get("text", "")

    payload = json.dumps({
        "model": "openai/gpt-oss-20b",
        "messages": [{"role": "user", "content": "Summarize in 2-3 lines: " + text}],
    }).encode()

    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=payload,
        headers={
            "Authorization": "Bearer " + os.environ["GROQ_API_KEY"],
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0",
        },
    )
    with urllib.request.urlopen(req, timeout=25) as r:
        data = json.load(r)

    summary = data["choices"][0]["message"]["content"]
    return {"statusCode": 200, "body": json.dumps({"summary": summary})}