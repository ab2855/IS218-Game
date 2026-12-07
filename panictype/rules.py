"""Pure typing rules and small interchangeable mistake-response policies."""

# Cheerful stories are intentionally contrasted with the optional horror effects.
# Keep passage IDs stable so existing history still belongs to the same records.
# PASSAGES AND LIMITS — the server chooses the text, pacer speed and timeout.
PASSAGES = {
    "hallway": "The hallway sparkled as rainbow unicorns delivered cupcakes to their friends. A tiny dragon knitted scarves for chilly clouds, and everyone received a hug just for trying their best.",
    "library": "The library hosted a tea party for polite little frogs. A bunny shared her last cookie, the sunshine brought extra blankets, and every story ended with someone helping a new friend.",
    "station": "The station welcomed a train full of fluffy puppies and cheerful penguins. They planted rainbow flowers, traded kind notes, and made sure nobody had to eat their picnic lunch alone.",
}
PACER_WPM = 40
TIME_LIMIT = 180
MAX_EVENTS = 5000


# COURSE PATTERN EXPERIMENT — these policies are exercised by the tests, not unused code.
def every_error(timestamp_ms, last_trigger_ms):
    return True


def cooldown_error(timestamp_ms, last_trigger_ms):
    return last_trigger_ms is None or timestamp_ms - last_trigger_ms >= 3000


def triggers(timestamps, policy):
    last = None
    output = []
    for timestamp in timestamps:
        if policy(timestamp, last):
            output.append(timestamp)
            last = timestamp
    return output


def conditional_triggers(timestamps, cooldown):
    last = None
    output = []
    for timestamp in timestamps:
        if not cooldown or last is None or timestamp - last >= 3000:
            output.append(timestamp)
            last = timestamp
    return output


# SERVER SCORING — browser statistics are only hints; validate the complete event stream here.
def score(passage, events, elapsed_ms):
    if type(elapsed_ms) is not int or not 0 < elapsed_ms <= TIME_LIMIT * 1000:
        raise ValueError("Race duration must be positive and no longer than 180 seconds.")
    if not isinstance(events, list) or not events or len(events) > MAX_EVENTS:
        raise ValueError("Missing or oversized typing evidence.")
    # Replay each insertion/deletion, counting attempts even when a letter is later removed.
    buffer = ""
    correct = attempts = mistakes = 0
    for event in events:
        if not isinstance(event, dict):
            raise ValueError("Invalid typing event.")
        if event.get("type") == "insert":
            char = event.get("char")
            if not isinstance(char, str) or len(char) != 1:
                raise ValueError("Insert one character at a time.")
            if not passage.startswith(buffer) or len(buffer) >= len(passage):
                raise ValueError("Correct the wrong character before typing onward.")
            attempts += 1
            if char == passage[len(buffer)]:
                correct += 1
            else:
                mistakes += 1
            buffer += char
        elif event.get("type") == "delete":
            if not buffer:
                raise ValueError("Cannot delete from an empty passage.")
            buffer = buffer[:-1]
        else:
            raise ValueError("Unsupported typing event.")
    if buffer != passage:
        raise ValueError("Finish the exact passage before saving.")
    # A standard typing word is five characters. Compare server time against the pacer.
    pacer_ms = round(len(passage) / 5 / PACER_WPM * 60000)
    outcome = "win" if elapsed_ms < pacer_ms else "tie" if elapsed_ms == pacer_ms else "loss"
    return {
        "wpm": round(correct / 5 / (elapsed_ms / 60000), 2),
        "accuracy": round(correct / attempts * 100, 2),
        "mistakes": mistakes,
        "correct": correct,
        "attempts": attempts,
        "elapsed_ms": elapsed_ms,
        "outcome": outcome,
    }
