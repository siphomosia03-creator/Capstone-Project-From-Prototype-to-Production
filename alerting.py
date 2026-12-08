import os
import requests
import json

def send_slack_alert(message: str, drift_score: float = None):
    """Sends a mock payload to a Slack webhook."""
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    
    if not webhook_url:
        print("WARNING: SLACK_WEBHOOK_URL environment variable not set.")
        print(f"MOCK SLACK PAYLOAD: {message}")
        return False
        
    payload = {
        "text": message,
        "blocks": [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*MLOps Alert*\n{message}\n*Drift Score:* {drift_score}"
                }
            }
        ]
    }
    
    try:
        response = requests.post(
            webhook_url, 
            data=json.dumps(payload), 
            headers={"Content-Type": "application/json"}
        )
        if response.status_code == 200:
            print("Successfully sent Slack alert.")
            return True
        else:
            print(f"Failed to send alert. Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"Error sending webhook: {e}")
        return False