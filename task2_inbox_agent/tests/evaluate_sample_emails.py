import json
import httpx
from pathlib import Path

data_file = Path(__file__).parent.parent / "data" / "sample_emails.json"
emails = json.loads(data_file.read_text(encoding="utf-8-sig"))

results = []
with httpx.Client(timeout=600) as client:
    for email in emails:
        try:
            response = client.post(
                "http://127.0.0.1:8001/process-email",
                json={
                    "sender": email["sender"],
                    "subject": email["subject"],
                    "body": email["body"]
                }
            )
            result = {
                "id": email["id"],
                "subject": email["subject"],
                "status_code": response.status_code,
                "success": response.status_code == 200
            }
            if response.status_code == 200:
                body = response.json()
                result["draft_created"] = bool(body.get("draft"))
                result["needs_human_review"] = body.get("needs_human_review")
                result["review_id"] = body.get("review_id")
            else:
                result["error"] = response.text[:500]
            results.append(result)
            print(f"Processed {len(results)}/ {len(emails)}: {email['subject']}", flush=True)
        except Exception as exc:
            results.append({
                "id": email["id"],
                "subject": email["subject"],
                "success": False,
                "error": str(exc)
            })

output_file = data_file.parent / "evaluation_results.json"
output_file.write_text(json.dumps(results, indent=2), encoding="utf-8")

successful = sum(r["success"] for r in results)
drafts = sum(r.get("draft_created", False) for r in results)

print(f"Emails tested: {len(results)}")
print(f"Successful API responses: {successful}")
print(f"Drafts created: {drafts}")
print(f"Failures: {len(results) - successful}")
print(f"Results saved to: {output_file}")

