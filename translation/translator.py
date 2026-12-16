import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PYTHON = ROOT / ".venv-translate" / "bin" / "python"

ENGINE = ROOT / "translation" / "engine.py"


def translate_all(text, source="en"):

    if not PYTHON.is_file():
        raise RuntimeError(
            "Translation environment is not installed."
        )

    request = {
        "text": text,
        "source": source
    }

    try:
        process = subprocess.run(
            [str(PYTHON), str(ENGINE)],
            input=json.dumps(
                request, ensure_ascii=False
            ),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=180
        )

    except subprocess.TimeoutExpired as error:
        raise RuntimeError(
            "Translation timed out."
        ) from error

    try:
        response = json.loads(process.stdout)

    except json.JSONDecodeError as error:
        raise RuntimeError(
            process.stderr.strip()
            or "Invalid response from translation engine."
        ) from error

    if process.returncode != 0 or not response.get("success"):
        raise RuntimeError(
            response.get("error", "Translation failed.")
        )

    return response["translations"]
