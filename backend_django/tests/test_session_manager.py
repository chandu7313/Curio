"""
Tests for Conversational Session Management & Bounded Memory
"""
from apps.conversations.services.session_manager import (
    generate_session_id,
    create_explanation_session,
    is_same_selection_session,
    add_session_message,
    update_last_session_message,
    summarize_conversation_history,
    get_bounded_history,
)

def test_session_lifecycle():
    """Verify session creation, selection comparison, and message tracking."""
    context = {
        'selectedText': 'Python Iterators',
        'paragraph': 'Iterators implement __iter__ and __next__.',
        'pageTitle': 'Python Docs',
    }
    session = create_explanation_session(context, level='intermediate', provider='gemini')
    assert session['sessionId'].startswith('curio_sess_')
    assert session['selectedText'] == 'Python Iterators'
    assert is_same_selection_session(session, context) is True
    assert is_same_selection_session(session, {'selectedText': 'Different Text'}) is False

    # Add user message
    add_session_message(session, {'role': 'user', 'content': 'How do iterators work?'})
    assert len(session['messages']) == 1

    # Add assistant response and update streaming
    add_session_message(session, {'role': 'assistant', 'content': 'They use __next__', 'status': 'streaming'})
    update_last_session_message(session, 'They maintain state and return items via __next__().', status='completed')
    assert session['messages'][-1]['content'] == 'They maintain state and return items via __next__().'
    assert session['messages'][-1]['status'] == 'completed'

def test_bounded_history_pruning_and_summary():
    """Verify history window is capped at max_turns with summary for older turns."""
    context = {'selectedText': 'Generators'}
    session = create_explanation_session(context)

    # Add 10 turns (5 Q&A pairs)
    for i in range(5):
        add_session_message(session, {'role': 'user', 'content': f'Question {i}'})
        add_session_message(session, {'role': 'assistant', 'content': f'Answer {i} explaining topic.'})

    assert len(session['messages']) == 10

    # Get bounded history with max 4 turns
    bounded = get_bounded_history(session, max_turns=4)
    assert len(bounded['recentHistory']) == 4
    assert bounded['recentHistory'][0]['content'] == 'Question 3'
    assert bounded['recentHistory'][-1]['content'] == 'Answer 4 explaining topic.'
    assert 'Question 0' in bounded['summary']

