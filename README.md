# Python Coding Agent

A lightweight command-line coding agent built from scratch in Python. It uses an LLM to inspect a project, read and modify source files, execute Python programs, and verify fixes through an iterative tool-calling loop.

This project explores how coding agents work at the application level using the OpenAI SDK with OpenRouter, standard library filesystem tools, and explicit conversation history. The included calculator is a small test project for experimenting with automated debugging.

## Features

- **Tool calling** — exposes four typed tool schemas and dispatches model requests to Python functions.
- **Iterative execution** — maintains assistant and tool messages across up to 20 model iterations.
- **Project inspection** — lists directory contents and reads files with a 10,000-character limit.
- **Code modification** — creates or overwrites files and creates missing parent directories.
- **Runtime verification** — executes Python scripts with optional arguments, captures stdout and stderr, and enforces a 30-second subprocess timeout.
- **Error feedback** — sends tool execution errors back to the model so it can attempt recovery.
- **Verbose mode** — displays requested tools, their arguments, execution results, and per-request token usage.

## Getting started

### Prerequisites

- Python 3.13 or newer
- [uv](https://docs.astral.sh/uv/) for dependency management
- An [OpenRouter API key](https://openrouter.ai/settings/keys) with access to a tool-capable model

### Installation

```bash
git clone https://github.com/subhanchaudry/python-coding-agent.git
cd python-coding-agent
uv sync
cp .env.example .env
```

Open `.env` and set your own API key locally.

```dotenv
OPENROUTER_API_KEY=your_openrouter_api_key
```

The real `.env` is ignored by Git. Never commit credentials.

### Usage

Run commands from the repository root.

```bash
uv run main.py "List the files in the working directory"
uv run main.py "Explain how the calculator renders results"
uv run main.py "Run tests.py and summarize the results" --verbose
```

The current model is `openrouter/free`, configured in `main.py`. Model availability, tool selection, token usage, and request limits depend on OpenRouter. Use a tool-capable model if changing this setting.

## How it works

```mermaid
flowchart TD
    A[User prompt] --> B[LLM with tool schemas]
    B --> C{Tool calls?}
    C -->|Yes| D[Dispatch and execute tools]
    D --> E[Append tool results]
    E --> B
    C -->|No| F[Final response]
```

The application maintains a list of system, user, assistant, and tool messages. When the model requests a tool, the dispatcher parses its JSON arguments, injects the application-controlled working directory, executes the function, and returns a tool message with the matching call ID. The model receives the updated history on its next request.

| Tool | Description |
| --- | --- |
| `get_files_info` | List file names, sizes, and directory status. |
| `get_file_content` | Read a regular text file up to the configured character limit. |
| `write_file` | Create or overwrite a file with the supplied content. |
| `run_python_file` | Execute a Python script and return captured output. |

## Example debugging workflow

The project was used to reproduce and fix an operator-precedence regression in the calculator. With addition incorrectly assigned a higher precedence than multiplication, `3 + 7 * 2` returned `20` instead of `17`.

Given the prompt below, the agent inspected the source, reproduced the error, corrected the precedence, reran the calculation, and verified the existing test suite.

```bash
uv run main.py "Fix the bug: 3 + 7 * 2 shouldn't be 20." --verbose
```

The verified result after the repair was:

```json
{
  "expression": "3 + 7 * 2",
  "result": 17
}
```

All nine calculator unit tests passed after the repair. The repository contains the corrected calculator. This example documents the development exercise and does not imply that every model run will reproduce the same tool sequence.

## Project structure

```text
python-coding-agent/
├── main.py                    # CLI and agent loop
├── call_function.py            # Tool registry and dispatcher
├── prompts.py                  # System prompt and debugging workflow
├── config.py                   # File read limit
├── functions/
│   ├── get_files_info.py
│   ├── get_file_content.py
│   ├── write_file.py
│   └── run_python_file.py
├── calculator/
│   ├── main.py                 # Example application
│   ├── pkg/
│   │   ├── calculator.py       # Expression evaluation
│   │   └── render.py           # JSON output
│   └── tests.py                # Calculator unit tests
├── test_*.py                   # Manual tool test scripts
├── .env.example
├── pyproject.toml
└── uv.lock
```

## Testing

Run the calculator's nine unit tests without making an API request.

```bash
uv run calculator/tests.py
uv run calculator/main.py "3 + 7 * 2"
```

The root-level test scripts exercise successful tool calls and error handling.

```bash
uv run test_get_files_info.py
uv run test_get_file_content.py
uv run test_run_python_file.py
uv run test_write_file.py
```

The write test intentionally overwrites `calculator/lorem.txt` and `calculator/pkg/morelorem.txt`. Run it on disposable test data. To exercise truncation, first place a text file containing more than 10,000 characters at `calculator/lorem.txt`; the small fixture in this repository reflects the earlier overwrite test.

## Safety and limitations

This is an educational prototype intended for trusted local projects. It is not a production security boundary.

- Paths are normalized and checked against the configured `./calculator` directory, but symbolic links can escape those checks.
- Python subprocesses run with the user's privileges and inherit the environment. They are not isolated by the working-directory setting or timeout.
- Model-generated writes replace entire files. Use version control and review changes before relying on them.
- File contents, tool results, and prompts can be transmitted to the configured LLM provider. Do not use confidential data or credentials as test inputs.
- The agent limits model iterations and file-read length, but it does not implement cumulative token budgets, robust rate-limit recovery, or comprehensive schema validation.

## Learning context

Built while completing Boot.dev's *Build an AI Agent in Python* course and experimenting with tool-call reliability, multi-step debugging, and error recovery. The implementation is a foundation for exploring more robust coding agents, evaluation harnesses, targeted editing, and isolated execution.
