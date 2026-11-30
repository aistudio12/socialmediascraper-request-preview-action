"""Create an isolated runtime, install fixed dependencies, then preview over stdio."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    if sys.version_info < (3, 11) or os.name == "nt":
        print("This candidate requires Linux/macOS and Python 3.11+.", file=sys.stderr)
        return 2
    action = Path(__file__).parent.parent.resolve()
    base = os.environ.get("RUNNER_TEMP", tempfile.gettempdir())
    environment = Path(tempfile.mkdtemp(prefix="smp-runtime-", dir=base))
    setup_env = {key: value for key, value in os.environ.items() if key in {"PATH", "SYSTEMROOT", "TMPDIR", "TEMP", "TMP"}}
    setup_env["HOME"] = str(environment)
    try:
        subprocess.run([sys.executable, "-I", "-m", "venv", str(environment / "venv")],
                       check=True, env=setup_env, capture_output=True, timeout=60)
        python = str(environment / "venv/bin/python")
        subprocess.run([python, "-I", "-m", "pip", "--isolated", "install", "--disable-pip-version-check",
                        "--no-input", "--no-cache-dir", "--only-binary=:all:", "--index-url", "https://pypi.org/simple",
                        "-r", str(action / "requirements.lock")],
                       check=True, env=setup_env, capture_output=True, timeout=180)
        subprocess.run([python, "-I", "-m", "pip", "--isolated", "install", "--no-deps", "--no-build-isolation",
                        "--disable-pip-version-check", "--no-input", "--no-cache-dir", str(action / "vendor")],
                       check=True, env=setup_env, capture_output=True, timeout=60)
        client_env = {key: value for key, value in os.environ.items()
                      if key in {"PATH", "SYSTEMROOT", "RUNNER_TEMP", "GITHUB_OUTPUT", "SMP_OPERATION_ID",
                                 "SMP_PARAMETERS_JSON", "SMP_IDEMPOTENCY_KEY"}}
        client_env["OTEL_SDK_DISABLED"] = "true"
        result = subprocess.run([python, "-I", str(action / "scripts/preview.py")],
                                env=client_env, timeout=40, check=False)
        return result.returncode
    except (subprocess.SubprocessError, OSError):
        print("Action setup/runtime failed. No request inputs or credentials are logged.", file=sys.stderr)
        return 3
    finally:
        shutil.rmtree(environment, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
