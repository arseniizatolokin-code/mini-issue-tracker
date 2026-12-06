"""LR3 step 5: run frozen T0 and T1 on R0, M1, M2, M3 (same app files, only the test set changes)."""
import re, shutil, subprocess, sys, time, statistics
from pathlib import Path
REPO = Path(sys.argv[1]); WT = Path(sys.argv[2]); OUT = REPO / "reports/lr3"
PY = str(REPO / ".venv/Scripts/python.exe")
def git(*a, cwd=REPO): return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, encoding="utf-8").stdout.strip()
codes = {"R0": REPO, "M1": WT / "m1", "M2": WT / "m2", "M3": WT / "m3"}
code_ref = {"R0": "lab02-implemented", "M1": "lr3-m1", "M2": "lr3-m2", "M3": "lr3-m3"}
sets = {"T0": "lab02-implemented", "T1": sys.argv[3]}
work = Path(sys.argv[4]); shutil.rmtree(work, ignore_errors=True)
rows = []
for sname, sref in sets.items():
    for cname in codes:
        d = work / f"{sname}-{cname}"; d.mkdir(parents=True)
        # app/ from the code version, tests/ from the frozen test set (both via git archive of the exact commits)
        for ref, sub in ((code_ref[cname], "app"), (sref, "tests")):
            z = d / f"{sub}.zip"
            subprocess.run(["git", "archive", "--format=zip", "-o", str(z), ref, sub], cwd=REPO, check=True)
            import zipfile; zipfile.ZipFile(z).extractall(d); z.unlink()
        (d / "pyproject.toml").write_text((REPO / "pyproject.toml").read_text(encoding="utf-8"), encoding="utf-8")
        times = []
        for _ in range(3 if cname == "R0" else 1):
            t = time.perf_counter()
            p = subprocess.run([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "no:warnings", "-rf", "--tb=line"],
                               cwd=d, capture_output=True, text=True, encoding="utf-8", errors="replace", env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"})
            times.append(time.perf_counter() - t)
        log = OUT / f"{sname.lower()}-{cname.lower()}.log"
        log.write_text(f"code={code_ref[cname]} {git('rev-parse', code_ref[cname])}\ntests={sref} {git('rev-parse', sref)}\n\n{p.stdout}", encoding="utf-8")
        summary = p.stdout.strip().splitlines()[-1]
        failed = re.findall(r"^FAILED (\S+)", p.stdout, re.M)
        rows.append((sname, cname, summary, failed, statistics.median(times)))
        print(sname, cname, summary, failed, f"{statistics.median(times):.2f}s", flush=True)
import json
(OUT / "matrix-raw.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
