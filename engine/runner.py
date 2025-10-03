import subprocess, json, pathlib
ENGINE_DIR = pathlib.Path(__file__).resolve().parent / "src"

def classify(desc: str) -> dict:
    code = f'walker ClassifyOne {{ has desc: str; can json with `root entry {{ print("{{\\"category\\":\\"General\\",\\"urgency\\":2,\\"agent\\":\\"Desk\\"}}"); }} }} with entry {{ ClassifyOne(desc="{desc}") spawn root; }}'
    # For brevity we inline code, but you should run your real files
    out = subprocess.run(["jac","run","-"], input=code.encode(), cwd=ENGINE_DIR, capture_output=True, check=True)
    return json.loads(out.stdout.decode())

# Later: use classify() inside backend/crud.create_issue instead of Python rules
