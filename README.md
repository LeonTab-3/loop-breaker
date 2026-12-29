# loop-breaker

> Stops Claude Code from re-running the same failing command over and over.

A small [Claude Code](https://code.claude.com) plugin. Requires `python3` on your PATH.

## Install
```
/plugin marketplace add LeonTab-3/loop-breaker
/plugin install loop-breaker@loop-breaker
```

## The problem
An agent runs a command, it fails, it says it fixed it, and runs the same command again. Every round costs tokens.

## What it does
- Counts identical failing Bash commands per session.
- After 2 failures the 3rd identical run is **blocked** and Claude is told to change approach.
- The counter resets as soon as a file is edited or you send a new prompt, so normal test-fix cycles are untouched.

Set `LOOP_BREAKER_LIMIT` to change the threshold. No network access; state is a small JSON file.

## Limits
Only exact command matches are counted. Files changed by shell commands do not reset the counter.

## Development
```
python3 -m unittest discover -s tests
claude plugin validate .
```
Issues and pull requests are welcome.

## License
MIT
