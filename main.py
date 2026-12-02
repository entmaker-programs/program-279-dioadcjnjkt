"""
The default character program.

Each run, the AI reads the chat and acts through tools until it chooses to idle:

1. Build the context (prompt.py) and the recent chat history.
2. Ask the AI for its next step. It can call send_message or idle (tools.py).
3. Run its tool calls and show it the results, plus anything new in the chat.
4. Repeat until it idles or uses up max_steps.

To change how the character behaves, edit its prompt and style instructions. To give
it new abilities, add tools in tools.py.
"""

from entmaker import (
    calculate_charge_for_ai_response,
    get_ai_response,
    get_events,
    idle,
    info,
    parameters,
    reserve_charge,
)

import pytz

from prompt import build_context, events_turn
from tools import TOOLS, run_tool_call

model = parameters['model']
max_output_tokens = parameters['max_output_tokens']
reasoning = None
if parameters['reasoning'] != '':
    reasoning = parameters['reasoning']
tz = pytz.timezone(info.chat_timezone)

# Start from the standing context and the recent chat history
events = get_events(None, parameters['new_event_limit'])
turns = [
    {'data': build_context()},
    events_turn(events, tz, 'Recent chat messages, oldest first:'),
]
last_event_id = None
if len(events) > 0:
    last_event_id = str(events[-1].id)

# Make sure the whole run is affordable before starting, so the character doesn't stop
# halfway through a thought. If it isn't, this idles until there is enough charge and
# ends the run.
reserve_charge(parameters['max_steps'] * calculate_charge_for_ai_response(
    turns, model, tools=TOOLS, reasoning=reasoning, max_output_tokens=max_output_tokens))

done = False
step = 0
while not done and step < parameters['max_steps']:
    step += 1

    # Ask the AI what to do, then add its turn to the conversation so it remembers it
    response = get_ai_response(
        turns, model, tools=TOOLS, reasoning=reasoning, max_output_tokens=max_output_tokens)
    turns.append(response)

    # Text alone does nothing; remind the AI how to act
    if len(response.tool_calls) == 0:
        turns.append({'data': 'Nobody sees that unless you call send_message. Call idle when you are done.'})
        continue

    # Run each tool call and show the AI its result
    for call in response.tool_calls:
        result, done = run_tool_call(call)
        turns.append({'tool_result': result, 'tool_call_id': call.id})
        if done:
            break

    # Show the AI anything that happened in the chat while it was acting
    if not done:
        new_events = get_events(last_event_id, parameters['new_event_limit'])
        if len(new_events) > 0:
            last_event_id = str(new_events[-1].id)
            turns.append(events_turn(new_events, tz, 'New chat messages:'))

# Never end a run without idling, or the character would only wake when messaged
if not done:
    idle(parameters['default_idle_seconds'])
