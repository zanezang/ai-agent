# AI Coding Agent

A simple AI coding agent built with Python and the OpenAI Responses API.

The agent can inspect and modify files in a web project, run approved terminal commands, and iteratively use tool results to complete coding tasks.

## Features

* Read project files
* Create and modify project files
* Run restricted terminal commands
* List project files
* Restrict file access to the project directory
* Automatically send tool results back to the model
* Test changes with the project's build command
* Configurable project directory

## Tech Stack

* Python
* OpenAI Responses API
* Next.js
* React
* TypeScript

## Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file and add your OpenAI API key:

```text
OPENAI_API_KEY=your_api_key_here
```

Set the project directory in `agent.py`:

```python
PROJECT_DIR = "web"
```

Run the agent:

```bash
python agent.py
```

## Tools

The agent has access to:

* `read_file` — read files inside the project
* `write_file` — create or modify files
* `run_command` — run approved terminal commands
* `list_files` — inspect the project structure

## Security

File access is restricted to the configured project directory, and terminal commands are limited to an approved list.

## Example

This agent was used to build **Should I Buy This?**, a small Next.js web application that calculates cost per use and provides a simple purchase recommendation.
