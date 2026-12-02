from datetime import datetime


def sanitize(text):
    """
    Flatten text written by other chatters onto one line and remove quotes, so a
    message can't pass itself off as another chat line or as part of your
    instructions.
    """
    for char in '\'‘’"“”`':
        text = text.replace(char, '')
    return ' '.join(text.split())


def format_chat_line(event, tz):
    """One chat message as a single prompt line, e.g. '[Mon 09:14 PM] Ana: hi there'."""
    time_string = datetime.fromtimestamp(event.timestamp, tz=tz).strftime('%a %I:%M %p')
    return f'[{time_string}] {sanitize(event.sender.name)}: {sanitize(event.content)}'
