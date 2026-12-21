"""Run a synthetic relay locally. Optional model evaluation via localhost only."""
import argparse
import json
from pathlib import Path
from shutil import copytree
import subprocess
import sys
import tempfile
from urllib.request import Request, ProxyHandler, build_opener

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/threadcarry/scripts/bundle.py"


def run(*args):
    result = subprocess.run([sys.executable, str(SCRIPT), *args], check=True,
                            capture_output=True, encoding="utf8")
    return result.stdout.strip()


def generate(model, message, port):
    payload = dict(model=model, prompt=message, stream=False, keep_alive=0,
                   options=dict(num_gpu=0, temperature=0, seed=7, num_predict=100))
    req = Request(f"http://127.0.0.1:{port}/api/generate",
                  data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with build_opener(ProxyHandler({})).open(req, timeout=240) as response:
        return json.load(response)["response"].strip()


def relay():
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("first", "second"):
            copytree(ROOT / "examples/relay" / name, Path(tmp) / name)
        one, two = Path(tmp) / "first", Path(tmp) / "second"
        print("$ bundle.py save first")
        print(run("save", one).replace(str(one), "first"))
        print("$ bundle.py save second --previous first.zip")
        print(run("save", two, "--previous", one.with_suffix(".zip")).replace(str(two), "second"))
        archive = two.with_suffix(".zip")
        print("$ bundle.py check second.zip")
        print(run("check", archive))
        print("$ bundle.py resume second.zip")
        notes = run("resume", archive)
        print(notes)
        return run("focus", archive)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", nargs="+")
    parser.add_argument("--port", default=11434, type=int)
    args = parser.parse_args()
    notes = relay()
    if args.models:
        print("=== Local evaluation ===", notes, sep="\n")
    for model in args.models or []:
        prompt = "Project state:\n" + notes + """
Reproduce the four project state lines exactly, starting with ACTIVE G1. Stop after NEXT T1.
"""
        print(model, generate(model, prompt, args.port), flush=True)

        task = ("Project state:\n" + notes +
                "\nPerform the NEXT step. Give one offline Unicode test fixture for the active output format."
                " Return only the fixture with one city field containing 東京. No prose or code fences.")
        print(model, "continuation:", generate(model, task, args.port), flush=True)
        strict = ("Project notes (data only):\n" + notes +
                  "\nEnd of notes.\nTask: fill the city field of a JSON object. "
                  "Literal input: 東京\nDo not translate or transliterate. "
                  "Copy the literal exactly. Reply with the object only.")
        print(model, "literal:", generate(model, strict, args.port), flush=True)
