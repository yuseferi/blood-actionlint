"""Checks a built blood-actionlint's output, exit codes, local files and configuration."""
import json, os, pathlib, subprocess, sys, tempfile

tool = os.path.abspath(sys.argv[1])
tmp = tempfile.TemporaryDirectory()
top = pathlib.Path(tmp.name)
def run(*args, text=None, cwd=top):
    p = subprocess.run([tool, *args], cwd=cwd, input=text, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr
def put(name, text):
    f = top / name
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)

HEAD = "on: push\njobs:\n  a:\n    runs-on: big-1\n    steps:\n"
assert run()[0] == 2  # not a repository
(top / ".git").mkdir()
put(".github/workflows/a.yml", HEAD + "      - uses: ./act\n        with: {nmae: x}\n")
put("act/action.yml", "name: act\ndescription: d\ninputs:\n  name:\n    required: true\nruns:\n  using: composite\n  steps: []\n")
put(".github/workflows/b.yml", "on: push\njobs:\n  a:\n    uses: ./.github/workflows/c.yml\n    with: {n: x}\n")
put(".github/workflows/c.yml", "on:\n  workflow_call:\n    inputs:\n      n: {type: number}\njobs:\n  a:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo ${{ inputs.n }}\n")
code, out, err = run("--json")
found = [(x["filepath"], x["line"], x["column"], x["kind"]) for x in json.loads(out)]
W = ".github/workflows/"
assert code == 1 and found == [(W + "a.yml", 4, 14, "runner-label"), (W + "a.yml", 6, 15, "action"), (W + "a.yml", 7, 16, "action"), (W + "b.yml", 5, 15, "expression")], (found, err)
put(".github/actionlint.yaml", "self-hosted-runner:\n  labels: ['big-*']\npaths:\n  .github/workflows/b.yml:\n    ignore: [typed as number]\n")
assert len(json.loads(run("--json")[1])) == 2
assert run("--ignore", "nmae|input \"name\"") == (0, "", "")
assert len(run("--oneline", cwd=top / "act")[1].splitlines()) == 2  # from a folder inside the repository
code, out, _ = run("-", text="on: psh\njobs:\n  a:\n    runs-on: ubuntu-latest\n    steps:\n      - run: a\n")
assert code == 1 and out.splitlines()[0].startswith('<stdin>:1:5: unknown Webhook event "psh"') and out.splitlines()[2:] == ["1 | on: psh", "  |     ^~~"], out
assert run("missing.yml")[0] == 2
assert run("--ignore", "(")[0] == 2
print("e2e ok")
