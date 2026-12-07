#!/usr/bin/env python3
"""Prepare the Python environment and model artifacts before Docker Compose."""

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
REQUIREMENTS = ROOT / "backend" / "requirements.txt"
DATASET_CHECK = ROOT / "testing" / "1_data_validation.py"
PROFILE_SCRIPT = ROOT / "ml" / "scripts" / "profile_dataset.py"
TRAIN_SCRIPT = ROOT / "ml" / "scripts" / "train_baseline.py"
ARTIFACT_FILES = (
    "model.json",
    "preprocessing.joblib",
    "feature_schema.json",
    "metrics.json",
    "training_config.json",
    "shap_config.json",
)


def parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        key, separator, value = line.partition("=")
        if not separator:
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[key.strip()] = value
    return values


def artifact_status(directory: Path, version: str) -> tuple[bool, list[str]]:
    missing = [name for name in ARTIFACT_FILES if not (directory / name).is_file()]
    problems = [f"missing artifact: {name}" for name in missing]
    if missing:
        return False, problems

    for name in ("feature_schema.json", "metrics.json", "training_config.json", "shap_config.json"):
        try:
            with (directory / name).open(encoding="utf-8") as artifact_file:
                json.load(artifact_file)
        except (OSError, json.JSONDecodeError) as error:
            problems.append(f"invalid {name}: {error}")

    try:
        with (directory / "training_config.json").open(encoding="utf-8") as artifact_file:
            config = json.load(artifact_file)
        if config.get("model_version") != version:
            problems.append(f"training_config.json model_version must be {version}")
    except (OSError, json.JSONDecodeError):
        pass

    for name in ARTIFACT_FILES:
        if (directory / name).stat().st_size == 0:
            problems.append(f"empty artifact: {name}")
    return not problems, problems


def run(command: list[str], *, env: dict[str, str] | None = None) -> None:
    print("$ " + " ".join(shlex.quote(part) for part in command), flush=True)
    subprocess.run(command, cwd=ROOT, env=env, check=True)


def python_version(executable: Path) -> tuple[int, int]:
    result = subprocess.run(
        [str(executable), "-c", "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"cannot run {executable}")
    major, minor = result.stdout.strip().split(".")
    return int(major), int(minor)


def find_python311() -> list[str]:
    if sys.version_info[:2] == (3, 11):
        return [sys.executable]
    if os.name == "nt" and shutil.which("py"):
        probe = subprocess.run(["py", "-3.11", "--version"], capture_output=True, text=True, check=False)
        if probe.returncode == 0:
            return ["py", "-3.11"]
    executable = shutil.which("python3.11")
    if executable:
        return [executable]
    raise RuntimeError("Python 3.11 tidak ditemukan. Instal Python 3.11 lalu jalankan ulang program ini.")


def resolve_dataset(value: str) -> Path:
    dataset = Path(value)
    if not dataset.is_absolute():
        dataset = ROOT / dataset
    dataset = dataset.resolve()
    expected = (ROOT / "dataset.csv").resolve()
    if dataset != expected:
        raise RuntimeError(f"DATASET_PATH harus menunjuk ke {expected}, sesuai dataset yang dipasang Docker Compose.")
    if not dataset.is_file():
        raise RuntimeError(f"Dataset tidak ditemukan: {dataset}")
    return dataset


def ensure_pip(python: Path) -> None:
    result = subprocess.run(
        [str(python), "-m", "pip", "--version"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        run([str(python), "-m", "ensurepip", "--upgrade"])


def ensure_venv() -> Path:
    venv_python = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if venv_python.exists():
        if python_version(venv_python) != (3, 11):
            raise RuntimeError(f"{VENV} sudah ada tetapi bukan Python 3.11. Perbaiki atau hapus venv itu lalu ulangi.")
    else:
        command = find_python311() + ["-m", "venv", str(VENV)]
        run(command)
    ensure_pip(venv_python)
    run([str(venv_python), "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "-r", str(REQUIREMENTS)])
    return venv_python


def verify_artifact_loads(python: Path, directory: Path) -> None:
    code = (
        "import sys; from pathlib import Path; "
        f"sys.path.insert(0, {str(ROOT / 'backend')!r}); "
        "import joblib, xgboost as xgb; "
        f"p=Path({str(directory)!r}); joblib.load(p/'preprocessing.joblib'); "
        "m=xgb.Booster(); m.load_model(str(p/'model.json')); "
        "assert m.num_features() == 6, f'unexpected feature count: {m.num_features()}'; "
        "print('model and preprocessor load; features=6')"
    )
    run([str(python), "-c", code])


def main() -> int:
    settings = parse_env_file(ROOT / ".env")
    settings.update(os.environ)
    version = settings.get("MODEL_VERSION", "xgb-v1").strip()
    if not version or Path(version).name != version or version in {".", ".."}:
        raise RuntimeError("MODEL_VERSION harus berupa nama versi folder yang valid.")

    dataset = resolve_dataset(settings.get("DATASET_PATH", "dataset.csv"))

    artifact_root = ROOT / "artifacts" / "models" / "xgboost"
    configured_artifact_root = Path(settings.get("ARTIFACT_ROOT", str(artifact_root)))
    if not configured_artifact_root.is_absolute():
        configured_artifact_root = ROOT / configured_artifact_root
    if configured_artifact_root.resolve() != artifact_root.resolve():
        raise RuntimeError(
            f"ARTIFACT_ROOT harus {artifact_root}, sesuai volume model di docker-compose.yml."
        )
    artifact_dir = artifact_root / version

    print(f"MODEL_VERSION: {version}")
    print(f"Dataset: {dataset}")
    python = ensure_venv()
    env = os.environ.copy() | settings
    env["DATASET_PATH"] = str(dataset)
    env["ARTIFACT_ROOT"] = str(artifact_root)
    env["MODEL_VERSION"] = version

    run([str(python), str(DATASET_CHECK)], env=env)
    run([str(python), str(PROFILE_SCRIPT)], env=env)

    ready, problems = artifact_status(artifact_dir, version)
    if ready:
        print(f"Artefak {version} lengkap, memvalidasi model.")
    elif artifact_dir.exists():
        details = "\n".join(f"  - {problem}" for problem in problems)
        raise RuntimeError(
            f"Direktori artefak {artifact_dir} sudah ada tetapi tidak valid:\n{details}\n"
            "Program tidak menimpa artefak. Pilih MODEL_VERSION baru atau pindahkan direktori tersebut."
        )
    else:
        print(f"Artefak {version} belum ada. Menjalankan training.")
        run([str(python), str(TRAIN_SCRIPT)], env=env)
        ready, problems = artifact_status(artifact_dir, version)
        if not ready:
            details = "\n".join(f"  - {problem}" for problem in problems)
            raise RuntimeError(f"Artefak hasil training belum lengkap:\n{details}")

    verify_artifact_loads(python, artifact_dir)

    if not shutil.which("docker"):
        raise RuntimeError("Docker CLI tidak ditemukan. Instal dan jalankan Docker Desktop, lalu ulangi.")
    run(["docker", "info", "--format", "{{.ServerVersion}}"])
    run(["docker", "compose", "config", "-q"], env=env)
    run(["docker", "compose", "build"], env=env)

    print("\nSIAP DEPLOY")
    print("Jalankan: docker compose up -d --build")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"\nBELUM SIAP DEPLOY: {error}", file=sys.stderr)
        raise SystemExit(1)
