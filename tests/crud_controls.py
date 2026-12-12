"""The independent verifier must reject broken access control and missing CSRF protection."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run(output):
    output.mkdir(parents=True, exist_ok=True)
    results = []
    for fault, expected, relative, before, after in (
        ("shared-records", "ownership", "records/views.py", "Record.objects.filter(owner=request.user)", "Record.objects.all()"),
        ("missing-csrf", "csrf", "project/settings.py", '    "django.middleware.csrf.CsrfViewMiddleware",\n', ""),
    ):
        with tempfile.TemporaryDirectory(prefix="sdd-crud-control-") as directory:
            project = Path(directory) / "app"
            shutil.copytree(ROOT / "skills/crud-app/baseline", project, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.sqlite*", ".secret-key"))
            path = project / relative
            source = path.read_text()
            assert source.count(before) == 1, f"control mutation no longer matches {relative}"
            path.write_text(source.replace(before, after))
            report = output / f"{fault}.json"
            result = subprocess.run([sys.executable, str(ROOT / "skills/crud-app/verify/run.py"), "--project", str(project), "--output", str(report), "--allow-exec"], timeout=120)
            checks = json.loads(report.read_text())["checks"]
            detected = result.returncode == 1 and checks[expected]["status"] == "FAIL" and checks["startup"]["status"] == "PASS" and checks["cleanup"]["status"] == "PASS"
            results.append({"fault": fault, "expected_failed_check": expected, "detected": detected})
            print(f"CONTROL {fault}: {'PASS' if detected else 'FAIL'}", flush=True)
    (output / "summary.json").write_text(json.dumps(results, indent=2) + "\n")
    return 0 if all(row["detected"] for row in results) else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-exec", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "runs/crud-controls")
    args = parser.parse_args()
    if not args.allow_exec:
        parser.error("Review fixtures and supply --allow-exec")
    sys.exit(run(args.output))
