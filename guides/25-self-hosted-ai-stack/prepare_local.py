"""Prepare a single-user local lab from the pinned n8n starter kit."""
import os
import secrets
from pathlib import Path

SOURCE = "docker-compose.yml"
TARGET = "docker-compose.local.yml"


def harden(text):
    replacements = {
        "    - 11434:11434": '    - "127.0.0.1:11434:11434"',
        "      - 5678:5678": '      - "127.0.0.1:5678:5678"',
        "      - 6333:6333": '      - "127.0.0.1:6333:6333"',
        "      - ./shared:/data/shared": "      - ./shared:/data/shared:ro",
        "    - N8N_DIAGNOSTICS_ENABLED=false": (
            "    - N8N_DIAGNOSTICS_ENABLED=false\n"
            "    - N8N_BLOCK_ENV_ACCESS_IN_NODE=true\n"
            "    - N8N_RESTRICT_FILE_ACCESS_TO=/data/shared"
        ),
        "  container_name: ollama\n": (
            "  container_name: ollama\n  environment:\n"
            "    - OLLAMA_NO_CLOUD=1\n"
        ),
    }
    for original, replacement in replacements.items():
        if text.count(original) != 1:
            raise ValueError("Unexpected Compose layout; use the pinned kit revision.")
        text = text.replace(original, replacement, 1)
    return text


def new_env():
    values = {
        "POSTGRES_USER": "n8n",
        "POSTGRES_PASSWORD": secrets.token_hex(32),
        "POSTGRES_DB": "n8n",
        "N8N_ENCRYPTION_KEY": secrets.token_hex(32),
        "N8N_USER_MANAGEMENT_JWT_SECRET": secrets.token_hex(32),
        "N8N_DEFAULT_BINARY_DATA_MODE": "filesystem",
    }
    return "".join(f"{k}={v}\n" for k, v in values.items())


def prepare(root):
    root = Path(root)
    target, env = root / TARGET, root / ".env"
    if any(p.exists() or p.is_symlink() for p in (target, env)):
        raise FileExistsError("Existing configuration; refusing to overwrite.")
    if (root / "shared").is_symlink():
        raise ValueError("Refusing symlinked shared folder.")
    local = harden((root / SOURCE).read_text())
    (root / "shared").mkdir(exist_ok=True)
    fd = os.open(env, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(new_env())
    with target.open("x") as f:
        f.write(local)


if __name__ == "__main__":
    prepare(Path.cwd())
    print("Prepared docker-compose.local.yml and private .env. Inspect before starting.")
