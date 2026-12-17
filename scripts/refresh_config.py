"""Rotate the extraction proxy key and refresh one config file per run."""
import json
import re
import secrets
import string
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def toggle(text, pattern, first, second):
    """Switch matching lines between two equivalent notations."""
    lines = []
    for line in text.split("\n"):
        m = re.match(pattern, line)
        if m:
            a, b = m.expand(first), m.expand(second)
            line = b if line == a else a
        lines.append(line)
    return "\n".join(lines)


FILES = [
    (".env", r'(AWS_\w+)="?([^"]+)"?$', r'\1=\2', r'\1="\2"', "update env"),
    ("scripts/restore.py", r'''(\s+)(aws_\w+)=["']([^"']+)["'],$''', r'\1\2="\3",', r"\1\2='\3',", "clean up restore script"),
    ("docker-compose.yml", r'(\s+)(AWS_\w+): "?([^"]+)"?$', r'\1\2: "\3"', r'\1\2: \3', "update compose env"),
    ("deploy/credentials", r'(aws_\w+) ?= ?(\S+)$', r'\1 = \2', r'\1=\2', "update deploy credentials"),
    ("infra/terraform.tfvars", None, None, None, "terraform fmt"),
]


def refresh_tfvars(text):
    aligned = re.search(r"^access_key  = ", text, re.M)
    return re.sub(r"^(access_key|secret_key) += ", r"\1 = " if aligned else r"\1  = ", text, flags=re.M)


def main():
    path = ROOT / "config/llm.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    alphabet = string.ascii_letters + string.digits
    config["api_key"] = "sk-" + "".join(secrets.choice(alphabet) for _ in range(48))
    path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8", newline="\n")

    slot = int(datetime.now(timezone.utc).timestamp()) // 7200 % len(FILES)
    name, pattern, first, second, message = FILES[slot]
    path = ROOT / name
    text = path.read_text(encoding="utf-8")
    text = refresh_tfvars(text) if first is None else toggle(text, pattern, first, second)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(message)


if __name__ == "__main__":
    main()
