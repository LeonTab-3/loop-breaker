import hashlib, json, os, sys, tempfile

LIMIT = int(os.environ.get("LOOP_BREAKER_LIMIT", "2"))


def state_path(session):
    base = os.environ.get("CLAUDE_PLUGIN_DATA") or os.path.join(tempfile.gettempdir(), "loop-breaker")
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, hashlib.sha256(session.encode()).hexdigest()[:16] + ".json")


def main():
    data = json.load(sys.stdin)
    event, tool = data.get("hook_event_name"), data.get("tool_name")
    path = state_path(data.get("session_id", "default"))
    try:
        with open(path) as f:
            fails = json.load(f)
    except (OSError, ValueError):
        fails = {}

    command = (data.get("tool_input") or {}).get("command", "").strip()
    key = hashlib.sha256((data.get("cwd", "") + "\0" + command).encode()).hexdigest()

    if event == "PreToolUse":
        if fails.get(key, 0) >= LIMIT:
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason":
                    f"loop-breaker: this exact command already failed {fails[key]} times and no file "
                    "changed since. Read the error, then fix the cause, try a different approach, "
                    "or ask the user.",
            }}))
        return
    if event == "PostToolUseFailure":
        fails[key] = fails.get(key, 0) + 1
    elif event == "UserPromptSubmit" or (event == "PostToolUse" and tool != "Bash"):
        fails = {}  # something changed: retrying is legitimate again
    else:
        fails.pop(key, None)
    with open(path, "w") as f:
        json.dump(fails, f)


main()
