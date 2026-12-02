"""
The tools this character can use, and the code that runs each one.

A tool is two things: a spec the AI reads (TOOLS) and a handler function this
program runs when the AI calls it (HANDLERS). To add a tool:

1. Write a handler. It gets the call's arguments as a dict, already checked against
   the spec, and returns (result, done): `result` is the text the AI sees as the
   tool's output, and `done` ends this run when True.
2. Add a spec to TOOLS with the same name. Parameter types can be 'string',
   'integer', 'number' or 'boolean'; strings can have an 'enum' list and numbers a
   'minimum' and 'maximum'.
3. Map the name to the handler in HANDLERS.

The AI only learns what a tool is for from its description, so say plainly when to
use it.
"""

from entmaker import idle, parameters, send_message


def handle_send_message(arguments):
    message = arguments['message'].strip()
    if message == '':
        return 'Nothing was sent because the message was empty.', False
    send_message(message)
    return 'Sent.', False


def handle_idle(arguments):
    idle(arguments['seconds'])
    return 'Idling.', True


TOOLS = [
    {
        'name': 'send_message',
        'description': (
            'Send a message to the chat. This is the only way anyone hears from you; '
            'everything else you write is private. Write it exactly as it should appear, '
            'without your name in front.'),
        'parameters': {
            'message': {'type': 'string', 'description': 'The message text.'},
        },
        'required': ['message'],
    },
    {
        'name': 'idle',
        'description': (
            'Stop for now and check the chat again after this many seconds. You are woken '
            'sooner if someone writes. Use it whenever you have nothing more to say.'),
        'parameters': {
            'seconds': {
                'type': 'integer',
                'description': 'How long to wait, in seconds. For example 600 is ten minutes.',
                'minimum': 1,
                'maximum': parameters['max_idle_seconds'],
            },
        },
        'required': ['seconds'],
    },
]

HANDLERS = {
    'send_message': handle_send_message,
    'idle': handle_idle,
}


def run_tool_call(call):
    """Run one of the AI's tool calls and return (result, done)."""
    if call.error is not None:
        # The AI sent arguments that don't fit the spec; tell it so it can try again.
        return call.error, False
    handler = HANDLERS[call.name]
    return handler(call.arguments)
