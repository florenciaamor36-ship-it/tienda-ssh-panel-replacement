#!/usr/bin/env python3
"""Build and verify the standalone installer from the current application files."""
from __future__ import annotations

import base64
import hashlib
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INPUTS = {
    "PANEL_PY_B64": "panel.py",
    "DOCKERFILE_B64": "Dockerfile",
    "SSHD_CONFIG_B64": "sshd_config",
    "COMPOSE_B64": "docker-compose.yml",
}


def build() -> Path:
    template = (ROOT / "install.template.sh").read_text(encoding="utf-8")
    installer = template
    expected: dict[str, bytes] = {}
    for name, filename in INPUTS.items():
        source = (ROOT / filename).read_bytes()
        if not source:
            raise SystemExit(f"Refusing to package empty input: {filename}")
        expected[name] = source
        placeholder = f"__{name}__"
        if installer.count(placeholder) != 1:
            raise SystemExit(f"Expected exactly one {placeholder} in install.template.sh")
        installer = installer.replace(placeholder, base64.b64encode(source).decode("ascii"))

    if re.search(r"__[A-Z0-9_]+__", installer):
        raise SystemExit("Installer still contains unresolved placeholders")

    for name, source in expected.items():
        match = re.search(rf"^{name}='([A-Za-z0-9+/=]+)'$", installer, re.MULTILINE)
        if not match or base64.b64decode(match.group(1), validate=True) != source:
            raise SystemExit(f"Packaged content mismatch: {name}")

    output = ROOT / "install.sh"
    output.write_text(installer, encoding="utf-8")
    output.chmod(0o755)
    subprocess.run(["bash", "-n", str(output)], check=True)
    for name, filename in INPUTS.items():
        digest = hashlib.sha256(expected[name]).hexdigest()
        print(f"verified {filename} sha256={digest}")
    print(f"built and syntax-checked {output.name}")
    return output


if __name__ == "__main__":
    build()
