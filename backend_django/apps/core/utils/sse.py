"""
Curio Core — Server-Sent Events (SSE) Protocol Utilities
"""
import json
from typing import Any

def format_sse_event(event: str, data: Any) -> str:
    """
    Format event name and data according to W3C SSE standard:
    event: <event_name>\n
    data: <json_string>\n\n
    """
    if isinstance(data, (dict, list)):
        payload_str = json.dumps(data, separators=(',', ':'))
    else:
        payload_str = str(data)

    lines = payload_str.split('\n')
    data_lines = '\n'.join(f'data: {line}' for line in lines)
    return f'event: {event}\n{data_lines}\n\n'

