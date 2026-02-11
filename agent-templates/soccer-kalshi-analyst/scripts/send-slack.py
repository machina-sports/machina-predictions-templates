import json

from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError


def send_slack_message(request_data):
    if isinstance(request_data, str):
        try:
            request_data = json.loads(request_data)
        except (json.JSONDecodeError, TypeError) as e:
            return {
                "status": False,
                "data": {},
                "error": f"Invalid request_data format: {str(e)}",
                "message": "request_data must be a dictionary or valid JSON string"
            }

    if not isinstance(request_data, dict):
        return {
            "status": False,
            "data": {},
            "error": f"Invalid request_data type: {type(request_data).__name__}",
            "message": f"Expected dict or str, got {type(request_data).__name__}"
        }

    headers = request_data.get("headers", {})
    params = request_data.get("params", {})

    api_key = headers.get("api_key", "")
    if not api_key:
        return {
            "status": False,
            "data": {},
            "error": "Missing api_key",
            "message": "api_key is required in headers"
        }

    channel_id = params.get("channel_id")
    if not channel_id:
        return {
            "status": False,
            "data": {},
            "error": "Missing channel_id",
            "message": "channel_id is required in params"
        }

    message = params.get("message")
    if not message:
        return {
            "status": False,
            "data": {},
            "error": "Missing message",
            "message": "message is required in params"
        }

    slack_emoji = params.get("slack_emoji")
    slack_username = params.get("slack_username")
    thread_id = params.get("thread-id", None)

    client = WebClient(token=api_key)

    try:
        response = client.chat_postMessage(
            channel=channel_id,
            username=slack_username,
            icon_emoji=slack_emoji,
            text=message,
            thread_ts=thread_id,
        )
    except SlackApiError as e:
        err = e.response["error"]
        return {
            "status": False,
            "data": {},
            "error": f"Slack API Error: {err}",
            "message": f"Failed to send message: {err}",
        }

    thread_ts = response.get("ts")

    return {
        "status": True,
        "data": {"thread_ts": thread_ts},
        "message": "Message sent successfully.",
    }
