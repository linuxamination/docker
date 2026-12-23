import argparse
import os
import sys
from google import genai


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate Dockerfiles, docker-compose.yml, .dockerignore, and related Docker artifacts using Gemini."
    )
    parser.add_argument(
        "positional_args",
        nargs="*",
        help="Optional fallback positional args: [output_path] [task_prompt]",
    )
    parser.add_argument(
        "-o",
        "--output",
        dest="output_path",
        help="Target output file path (e.g., services/nginx-reverse-proxy/Dockerfile)",
    )
    parser.add_argument(
        "-p",
        "--prompt",
        dest="task_prompt",
        help="Task prompt describing the Docker artifact to generate",
    )
    parser.add_argument(
        "-m",
        "--model",
        dest="model_name",
        default=None,
        help="Gemini model name (defaults to GEMINI_MODEL env var or gemini-3.5-flash-lite)",
    )
    return parser.parse_args()


def resolve_inputs(args: argparse.Namespace) -> tuple[str, str, str]:
    output_path = (args.output_path or "").strip()
    task_prompt = (args.task_prompt or "").strip()

    if not task_prompt and len(args.positional_args) >= 1:
        first_pos = args.positional_args[0].strip()
        if not output_path and len(args.positional_args) >= 2:
            output_path = first_pos
            task_prompt = args.positional_args[1].strip()
        elif not output_path and first_pos.startswith("Create "):
            task_prompt = first_pos
        elif not output_path:
            output_path = first_pos
        else:
            task_prompt = first_pos

    model_name = (
        (args.model_name or "").strip()
        or os.environ.get("GEMINI_MODEL", "").strip()
        or "gemini-3.5-flash-lite"
    )

    if not output_path or not task_prompt:
        print(
            "Error: Both output path (-o/--output) and task prompt are required.",
            file=sys.stderr,
        )
        sys.exit(1)

    return output_path, task_prompt, model_name


def strip_code_fences(text: str) -> str:
    code = text.strip()
    if code.startswith("```"):
        lines = code.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        code = "\n".join(lines).strip()
    return code


def main() -> None:
    args = parse_args()
    output_path, task_prompt, model_name = resolve_inputs(args)

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("Error: GEMINI_API_KEY environment variable is not set.", file=sys.stderr)
        sys.exit(1)

    client = genai.Client(api_key=api_key)

    system_prompt = f"""Write a complete, production-ready Docker artifact for a DevOps / SRE engineer.

Task: {task_prompt}
Target file path: {output_path}

Requirements:
- Output ONLY raw file content matching the target file format (Dockerfile syntax, Compose YAML, .dockerignore patterns, JSON, YAML, or SQL).
- Do NOT wrap output in ```dockerfile, ```yaml, ```json, or ``` markdown fences, and do NOT include explanations outside comments.
- Follow container best practices: least privilege, healthchecks, explicit tags/versions, resource limits where applicable, and clean comments.
"""

    response = client.models.generate_content(
        model=model_name,
        contents=system_prompt,
    )

    code = strip_code_fences(response.text or "")
    if not code:
        print("Error: Empty response from Gemini.", file=sys.stderr)
        sys.exit(1)

    parent_dir = os.path.dirname(output_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(code + "\n")

    print(f"Generated {output_path} using model {model_name}")


if __name__ == "__main__":
    main()
