"""Build and smoke-test each distribution in its own disposable environment."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import venv

ROOT = Path(__file__).resolve().parents[1]

SMOKE = """
from importlib.metadata import distribution
from pathlib import Path
import sys

import agent_workflow
from agent_workflow import ExecutionReport, Task, TaskExecutionError, TaskReport, Workflow

dist = distribution("agent-workflow-toolkit")
assert dist.metadata["Name"] == "agent-workflow-toolkit"
assert dist.version == sys.argv[1]
assert dist.metadata["Requires-Python"] == ">=3.10"
assert Path(agent_workflow.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
licenses = [p for p in dist.files if p.name == "LICENSE" and ".dist-info" in str(p)]
assert any(p.read_text(encoding="utf-8") == Path("LICENSE").read_text(encoding="utf-8")
           for p in licenses), "Missing or incorrect MIT license"
output, report = Workflow([Task("double", lambda x: x * 2)]).run_with_report(3)
assert output == 6 and isinstance(report, ExecutionReport)
assert report.status == "succeeded" and isinstance(report.tasks[0], TaskReport)
print("Verified", dist.version, agent_workflow.__file__)
"""


def main():
    import tomllib  # Development check runs on Python 3.12.

    project = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))["project"]
    with TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        (work / "LICENSE").write_bytes((ROOT / "LICENSE").read_bytes())
        subprocess.run([sys.executable, "-m", "build", "--outdir", str(work)],
                       cwd=ROOT, check=True)
        for pattern in ("*.whl", "*.tar.gz"):
            artifact, = work.glob(pattern)
            env = work / artifact.suffix[1:]
            venv.create(env, with_pip=True)
            python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            subprocess.run([python, "-I", "-m", "pip", "install", "--no-deps",
                            "--no-cache-dir", str(artifact)], cwd=work, check=True)
            subprocess.run([python, "-I", "-c", SMOKE, project["version"]],
                           cwd=work, check=True)


if __name__ == "__main__":
    main()
