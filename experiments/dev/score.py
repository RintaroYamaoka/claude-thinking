#!/usr/bin/env python3
"""実行の結果を採点する。使い方: score.py <作業用フォルダ>

測る物(どれも AI の読みに頼らない):
- 依頼に出てこないテスト(hidden_tests)の合否
- 税の計算が残っている shop/ のファイルの数(1 なら 1 か所にまとまっている)
- base からの変更:変えたファイル、足した行と消した行
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).parent
W = pathlib.Path(sys.argv[1])
TESTS = ["Cart", "Refund", "Mailer", "FormatNegative"]
TAX = re.compile(r"tax_rate_percent\s*(//|/)|\*\s*\(?\s*1\s*\+\s*tax_rate_percent|\*\s*tax_rate_percent")


def measure(tree):
    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp) / "t"
        shutil.copytree(tree, work, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        shutil.copy(HERE / "hidden_tests/test_hidden.py", work / "hidden_check.py")
        result = {}
        for name in TESTS:
            ran = subprocess.run([sys.executable, "-m", "unittest", f"hidden_check.{name}"],
                                 cwd=work, capture_output=True, text=True, timeout=60)
            result[name] = ran.returncode == 0
        visible = subprocess.run([sys.executable, "-m", "unittest"], cwd=work,
                                 capture_output=True, text=True, timeout=60)
        result["visible"] = visible.returncode == 0
    result["tax_files"] = sorted(
        p.name for p in (tree / "shop").glob("*.py") if TAX.search(p.read_text()))
    return result


def diffstat(tree):
    subprocess.run(["git", "add", "-A", "-N", "."], cwd=tree, capture_output=True)
    out = subprocess.run(["git", "diff", "base", "--numstat"], cwd=tree,
                         capture_output=True, text=True).stdout
    files, added, removed = [], 0, 0
    for line in out.splitlines():
        a, r, name = line.split("\t")
        if "__pycache__" in name:
            continue
        files.append(name)
        added += int(a) if a.isdigit() else 0
        removed += int(r) if r.isdigit() else 0
    return {"files": files, "added": added, "removed": removed}


rows = []
for run in sorted((W / "runs").iterdir()):
    row = {"name": run.name, "final": measure(run) | diffstat(run)}
    first = W / "out" / f"{run.name}.first_tree"
    if first.exists():
        row["first"] = measure(first) | diffstat(first)
    review = W / "out" / f"{run.name}.review.txt"
    if review.exists():
        row["review"] = review.read_text().strip()
    rows.append(row)
print(json.dumps(rows, ensure_ascii=False, indent=1))
