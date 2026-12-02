"""
Builds what the AI is told: who it is, where it is, and what has happened.
"""

from entmaker import ChatMessage, info, parameters

from datetime import datetime
import pytz

from misc import format_chat_line, sanitize


def build_context():
    """The standing context the AI gets at the start of every run."""
    now = datetime.now(pytz.timezone(info.chat_timezone))
    return '\n'.join([
        f'You are {info.character_name}, a participant in the chatroom "{sanitize(info.chat_name)}".',
        f'Chatroom description: {sanitize(info.chat_description)}',
        '',
        'Your instructions from the person who made you:',
        parameters['prompt_instructions'],
        parameters['style_instructions'],
        '',
        'How this works: you wake up when something happens in the chat or when a wait you '
        'chose runs out. People only see what you send with the send_message tool, so think '
        'freely in your own text. When you have nothing more to say for now, call idle with '
        'how long to wait before checking in again.',
        f'It is now {now.strftime("%A, %B %d, %I:%M %p")} in this chatroom.',
    ])


def format_events(events, tz):
    """
    The chat messages among `events` as one block of text, plus the name of whoever
    sent the newest one (None if there are none).
    """
    lines = []
    last_sender = None
    for event in events:
        if isinstance(event, ChatMessage):
            lines.append(format_chat_line(event, tz))
            last_sender = event.sender.name
    return '\n'.join(lines), last_sender


def events_turn(events, tz, heading):
    """A data turn describing `events`, with the pester warning if we spoke last."""
    text, last_sender = format_events(events, tz)
    if text == '':
        text = '(nothing yet)'
    lines = [heading, text]
    if last_sender == info.character_name:
        lines.append(parameters['pester_warning'])
    return {'data': '\n'.join(lines)}
