"""
Curio Conversations — Conversational Session Management & Bounded Memory Engine
Provides session token generation, message tracking, bounded history windowing,
and conversational history summarization.
"""
import time
import math
import random
import string
from typing import Dict, List, Optional, Any

def generate_session_id() -> str:
    """Generate a unique session identifier."""
    # Base 36 timestamp + random alphanumeric string
    timestamp_base36 = hex(int(time.time() * 1000))[2:]
    rand_chars = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
    return f"curio_sess_{timestamp_base36}_{rand_chars}"

def create_explanation_session(
    context: Optional[Dict[str, Any]] = None,
    level: str = 'intermediate',
    provider: str = 'gemini'
) -> Dict[str, Any]:
    """Initialize a new explanation conversation session."""
    context = context or {}
    clean_selected_text = (context.get('selectedText') or context.get('text') or '').strip()
    session_id = generate_session_id()
    now_ms = int(time.time() * 1000)

    return {
        'sessionId': session_id,
        'selectedText': clean_selected_text,
        'surroundingContext': (
            context.get('paragraph') or
            context.get('surroundingParagraph') or
            context.get('surroundingContext') or ''
        ).strip(),
        'surroundingSentence': (
            context.get('sentence') or
            context.get('surroundingSentence') or ''
        ).strip(),
        'pageTitle': (context.get('pageTitle') or '').strip(),
        'pageUrl': (context.get('pageUrl') or '').strip(),
        'contentType': context.get('contentType') or 'general_text',
        'selectionType': context.get('selectionType') or 'word',
        'language': context.get('language'),
        'explanationLevel': level,
        'provider': provider,
        'model': context.get('model'),
        'createdAt': now_ms,
        'updatedAt': now_ms,
        'initialExplanation': '',
        'initialStatus': 'loading',
        'messages': [],
        'summary': '',
    }

def is_same_selection_session(active_session: Optional[Dict[str, Any]], new_context: Optional[Dict[str, Any]]) -> bool:
    """Check if a new selection context matches the active conversation session."""
    if not active_session or not active_session.get('selectedText'):
        return False
    if not new_context:
        return False

    new_text = (new_context.get('selectedText') or new_context.get('text') or '').strip()
    if not new_text:
        return False

    return active_session['selectedText'] == new_text

def summarize_conversation_history(messages: List[Dict[str, Any]]) -> str:
    """Condense prior question-answer turns into concise bullet points."""
    if not messages:
        return ''

    bullet_points = []
    i = 0
    while i < len(messages):
        user_msg = messages[i]
        assistant_msg = messages[i + 1] if i + 1 < len(messages) else None

        if user_msg and user_msg.get('role') == 'user':
            q = (user_msg.get('content') or '')[:120]
            a_snippet = ''
            if assistant_msg and assistant_msg.get('content'):
                first_line = assistant_msg['content'].split('\n')[0].lstrip('#').strip()
                a_snippet = first_line[:150]
            bullet_points.append(f'- Q: "{q}" -> A: {a_snippet}')
        i += 2

    return '\n'.join(bullet_points)

def add_session_message(session: Dict[str, Any], message: Dict[str, Any]) -> Dict[str, Any]:
    """Append a conversational turn to the session and trigger summarization when needed."""
    turn_id = f"msg_{hex(int(time.time() * 1000))[2:]}_{''.join(random.choices(string.ascii_lowercase + string.digits, k=4))}"
    turn = {
        'id': turn_id,
        'role': 'user' if message.get('role') == 'user' else 'assistant',
        'content': message.get('content', ''),
        'timestamp': int(time.time() * 1000),
        'status': message.get('status', 'completed'),
        'error': message.get('error'),
    }

    session.setdefault('messages', []).append(turn)
    session['updatedAt'] = int(time.time() * 1000)

    if len(session['messages']) > 8 and not session.get('summary'):
        session['summary'] = summarize_conversation_history(session['messages'][:-4])

    return session

def update_last_session_message(
    session: Dict[str, Any],
    full_text: str,
    status: str = 'streaming',
    error: Optional[str] = None
) -> None:
    """Update the streaming or completed content of the latest assistant message."""
    messages = session.get('messages', [])
    if messages and messages[-1].get('role') == 'assistant':
        messages[-1]['content'] = full_text
        messages[-1]['status'] = status
        messages[-1]['error'] = error
        session['updatedAt'] = int(time.time() * 1000)

def get_bounded_history(session: Optional[Dict[str, Any]], max_turns: int = 6) -> Dict[str, Any]:
    """
    Extract sliding window of recent conversation turns and prior summary.
    Prevents context token window exhaustion.
    """
    if not session or not session.get('messages'):
        return {'recentHistory': [], 'summary': ''}

    all_completed = [
        m for m in session['messages']
        if m.get('status') == 'completed' or (m.get('status') == 'streaming' and m.get('content'))
    ]

    if len(all_completed) <= max_turns:
        return {
            'recentHistory': [{'role': m['role'], 'content': m['content']} for m in all_completed],
            'summary': session.get('summary', ''),
        }

    pruned = all_completed[:-max_turns]
    recent = all_completed[-max_turns:]
    summary = session.get('summary') or summarize_conversation_history(pruned)

    return {
        'recentHistory': [{'role': m['role'], 'content': m['content']} for m in recent],
        'summary': summary,
    }

