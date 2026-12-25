"""Compares blood-actionlint with the original actionlint on a folder of workflow files.

usage: compare.py BLOOD_ACTIONLINT FOLDER [--half even|odd] [-v]

Problems are the same when file, line, column, kind and message are the same. The integrations with
ShellCheck and pyflakes are off. The text of YAML errors is not compared, only that there is one.
ACTIONLINT can name another actionlint program."""
import collections, json, os, pathlib, subprocess, sys
args = sys.argv[1:]
verbose = "-v" in args
half = args[args.index("--half") + 1] if "--half" in args else ""
tool, folder = args[0], pathlib.Path(args[1])
same, ours, theirs = (collections.Counter() for _ in range(3))
files = exact = 0
def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if not p.stdout.strip(): print("no output:", cmd[-1], p.stderr[:200])
    return json.loads(p.stdout or "[]") or []
def key(x):
    if x["kind"] == "syntax-check" and "could not parse as YAML" in x["message"]: return (0, 0, "yaml", "")
    return (x["line"], x["column"], x["kind"], x["message"])
for i, f in enumerate(sorted(p for p in folder.rglob("*") if p.suffix in (".yml", ".yaml"))):
    if half and (i % 2 == 0) != (half == "even"): continue
    files += 1
    b = {key(x) for x in run([os.environ.get("ACTIONLINT", "actionlint"), "-shellcheck=", "-pyflakes=", "-format", "{{json .}}", str(f)])}
    a = {key(x) for x in run([tool, "--json", str(f)])}
    exact += a == b
    for counter, group in ((same, a & b), (ours, a - b), (theirs, b - a)):
        for x in group: counter[x[2]] += 1
    if verbose:
        for who, group in (("us  ", a - b), ("them", b - a)):
            for x in sorted(group): print(who, f"{f.name}:{x[0]}:{x[1]} [{x[2]}]", x[3][:330])
print(f"{files} files, {exact} with exactly the same result. Same: {sum(same.values())}, only ours: {sum(ours.values())}, only actionlint's: {sum(theirs.values())}")
for k in sorted({*same, *ours, *theirs}): print(f"  {k}: same {same[k]}, only ours {ours[k]}, only actionlint's {theirs[k]}")
