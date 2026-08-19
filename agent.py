from openai import OpenAI
import json
import subprocess
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()
MODEL = "gpt-5.6-luna"

PROJECT_DIR = "../should-i-buy"

def safe_path(filename):
    path = os.path.abspath(filename)
    project_path = os.path.abspath(PROJECT_DIR)

    if not path.startswith(project_path + os.sep):
        raise ValueError("Access denied: file must be inside the project.")

    return path

def read_file(filename):
    try:
        with open(safe_path(filename), "r") as f:
            return f.read()
    except FileNotFoundError:
        return f"File not found: {filename}"
    except ValueError as e:
        return str(e)

def write_file(filename, content):
    try:
        path = safe_path(filename)

        os.makedirs(os.path.dirname(path), exist_ok=True)

        with open(path, "w") as f:
            f.write(content)

        return "File successfully written."

    except ValueError as e:
        return str(e)


def run_command(command):
    allowed_commands = ["ls", "pwd", "cat", "npm"]

    parts = command.split()

    if not parts:
        return "No command provided."

    command_name = parts[0]

    if command_name not in allowed_commands:
        return f"Command not allowed: {command_name}"

    result = subprocess.run(
        parts,
        capture_output=True,
        text=True,
        cwd=PROJECT_DIR
    )

    return result.stdout + result.stderr

def list_files():
    result = subprocess.run(
        ["find", ".", "-maxdepth", "3", "-type", "f"],
        capture_output=True,
        text=True,
        cwd=PROJECT_DIR
    )

    return result.stdout

tools = [
    {
        "type": "function",
        "name": "read_file",
        "description": "Read the contents of a file in the project.",
        "parameters": {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "The path of the file to read."
                }
            },
            "required": ["filename"]
        }
    },
    {
        "type": "function",
        "name": "write_file",
        "description": "Create or overwrite a file with the given content.",
        "parameters": {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "The path of the file to write."
                },
                "content": {
                    "type": "string",
                    "description": "The content to put in the file."
                }
            },
            "required": ["filename", "content"]
        }
    },
    {
        "type": "function",
        "name": "run_command",
        "description": "Run a safe terminal command in the project.",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "The terminal command to run."
                }
            },
            "required": ["command"]
        }
    },
    {
    "type": "function",
    "name": "list_files",
    "description": "List files in the web project so you can understand its structure.",
    "parameters": {
        "type": "object",
        "properties": {}
    }
},
]


previous_response_id = None

while True:
    user_input = input("\nEnter your prompt: ")

    if user_input.lower() in ["exit", "quit"]:
        break

    if previous_response_id is None:
        response = client.responses.create(
            model=MODEL,
            instructions="""
You are a coding agent working on the should-i-buy project.

IMPORTANT:
- The website is located in ../should-i-buy/.
- Always use paths beginning with ../should-i-buy/ when accessing website files.
- Never assume the current directory is the website directory.

Your job is to modify the project to fulfill the user's request.

Before making changes:
- Inspect relevant files.
- Understand the existing code.
- Make changes only when necessary.
- Use write_file to modify files.
- Use run_command to test your changes when appropriate.
- After making changes, run `npm run build`.
- If the build fails, inspect the error, fix the code, and run the build again.
- Stop when the build succeeds.
""",
            input=user_input,
            tools=tools
        )
    else:
        response = client.responses.create(
            model=MODEL,
            previous_response_id=previous_response_id,
            input=user_input,
            tools=tools
        )

    while True:
        tool_outputs = []

        for item in response.output:

            if item.type != "function_call":
                continue

            args = json.loads(item.arguments)

            if item.name == "read_file":
                result = read_file(args["filename"])

            elif item.name == "write_file":
                result = write_file(
                    args["filename"],
                    args["content"]
                )

            elif item.name == "run_command":
                result = run_command(args["command"])

            elif item.name == "list_files":
                result = list_files()

            else:
                result = f"Unknown tool: {item.name}"

            tool_outputs.append({
                "type": "function_call_output",
                "call_id": item.call_id,
                "output": result
            })

        if not tool_outputs:
            break

        response = client.responses.create(
            model=MODEL,
            previous_response_id=response.id,
            input=tool_outputs,
            tools=tools
        )

    previous_response_id = response.id

    print("\nAgent:", response.output_text)