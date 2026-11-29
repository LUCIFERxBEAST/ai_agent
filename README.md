# AI Coding Agent

A command-line AI agent that takes a natural-language task, plans a series of
tool calls, and works on a codebase to complete it, such as finding and fixing
a bug. Built as part of the [Boot.dev](https://www.boot.dev) AI agent project.

## How it works

The agent runs a loop: it sends the conversation and tool schemas to the model,
executes any function calls the model requests, feeds the results back, and
repeats until the model returns a final answer or hits a step limit.

### Available tools

| Tool | Purpose |
|------|---------|
| `get_files_info` | List files and directories |
| `get_file_content` | Read a file's contents |
| `run_python_file` | Run a Python file with optional arguments |
| `write_file` | Create or overwrite a file |

All paths are relative to a fixed working directory that is injected by the
program, so the model cannot operate outside it.

### Safeguards

- Maximum step limit to prevent runaway loops
- Duplicate tool-call detection (reset after any state-changing call)
- Retry with backoff on rate limits and connection errors
- Verbose mode to inspect token usage and every tool call/result

## Tech stack

- Python 3.14
- OpenAI Python SDK pointed at the [OpenRouter](https://openrouter.ai) API
- [uv](https://github.com/astral-sh/uv) for dependency management

## Setup

```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
uv sync
```

Create a `.env` file:

```
OPENROUTER_API_KEY=your_key_here
```

## Usage

```bash
uv run main.py "fix the bug: 3 + 7 * 2 should not equal 20"
uv run main.py "explain how the calculator renders output" --verbose
uv run main.py "add a test for division" --model <model-id> --max-steps 15
```

| Flag | Description |
|------|-------------|
| `--verbose` | Print prompts, token usage, and tool results |
| `--model` | OpenRouter model ID (must support tool calling) |
| `--max-steps` | Maximum agent loop iterations (default: 20) |

## Security note

This agent can write files and execute Python code. Only run it against
projects you're comfortable letting it modify, and never point it at sensitive
directories.

## Acknowledgements

Built following the Boot.dev "Build an AI Agent" project, with my own
extensions (OpenRouter support, retry logic, call deduplication).
