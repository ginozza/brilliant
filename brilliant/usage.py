"""Normalize explicit model counters without inspecting chat or tool content."""


def _counter(source, key, default=None):
    value = source.get(key, default)
    # Reject bool, floats, negative counts and coercion from user-controlled strings.
    if type(value) is not int or not 0 <= value <= 2**53 - 1:
        raise ValueError(key)
    return value


def extract(client, data):
    """Return per-request counters; cache hits are already part of normalized input."""
    try:
        if client == "codex" and data.get("hook_event_name") == "PostModelRequest":
            usage = data.get("token_usage")
            if not isinstance(usage, dict):
                return None
            scope = "request"
            incoming = _counter(usage, "input_tokens")
            outgoing = _counter(usage, "output_tokens")
            cached = _counter(usage, "cached_input_tokens", 0)
        elif (
            client == "claude"
            and data.get("hook_event_name") == "PostToolUse"
            and data.get("tool_name") == "Agent"
        ):
            result = data.get("tool_response")
            if not isinstance(result, dict) or result.get("status") != "completed":
                return None
            # Claude's Agent telemetry covers only the last request of the run.
            usage = result.get("usage")
            if not isinstance(usage, dict):
                return None
            scope = "subagent_last_request"
            cached = _counter(usage, "cache_read_input_tokens", 0)
            incoming = (
                _counter(usage, "input_tokens")
                + _counter(usage, "cache_creation_input_tokens", 0)
                + cached
            )
            outgoing = _counter(usage, "output_tokens")
        elif client == "antigravity" and data.get("hookEventName") == "PostInvocation":
            # Optional Gemini metadata. Ordinary Antigravity hooks omit this object.
            usage = data.get("usageMetadata")
            if not isinstance(usage, dict):
                return None
            scope = "invocation"
            incoming = _counter(usage, "promptTokenCount")
            cached = _counter(usage, "cachedContentTokenCount", 0)
            outgoing = _counter(usage, "candidatesTokenCount") + _counter(
                usage, "thoughtsTokenCount", 0
            )
        else:
            return None
    except ValueError:
        return None
    if cached > incoming or incoming + outgoing > 2**53 - 1:
        return None
    return {
        "scope": scope,
        "input_tokens": incoming,
        "output_tokens": outgoing,
        "cached_tokens": cached,
    }
