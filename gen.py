"""Writes data.blood from the tables in a checkout of rhysd/actionlint.

usage: gen.py ACTIONLINT_FOLDER"""
import pathlib, re, sys
src = pathlib.Path(sys.argv[1])
unq = lambda s: re.sub(r"\\(.)", lambda m: {"n": " ", "t": " "}.get(m[1], m[1]), s)
esc = lambda s: s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "$$")
S = r'"((?:[^"\\]|\\.)*)"'
text = (src / "popular_actions.go").read_text()
known, old = text.split("var OutdatedPopularActionSpecs")
rows = []
for spec, body in re.findall(r'^\t' + S + r': \{\n(.*?)^\t\},', known, re.M | re.S):
    ins, outs = [], []
    part = re.search(r'Inputs: ActionMetadataInputs\{(.*?)^\t\t\},', body, re.M | re.S)
    for _, name, req, dep, msg in re.findall(S + r':\s*\{' + S + r', (true|false), (true|false), ' + S + r'\}', part[1] if part else ""):
        ins.append(name + ("!" if req == "true" else "") + ("~" + unq(msg) if dep == "true" else ""))
    part = re.search(r'Outputs: ActionMetadataOutputs\{(.*?)^\t\t\},', body, re.M | re.S)
    if part: outs = re.findall(r'^\t+' + S + ':', part[1], re.M)
    flags = ("i" if "SkipInputs:" in body else "") + ("o" if "SkipOutputs:" in body else "")
    row = "\t".join([spec, flags, "|".join(ins), "|".join(outs)])
    assert row.count("\t") == 3
    rows.append(row)
old = re.findall(r'^\t' + S + ':', old, re.M)
hooks = re.findall(r'^\t' + S + r':\s*(nil|\{.*\}),', (src / "all_webhooks.go").read_text(), re.M)
avail = (src / "availability.go").read_text()
out = ['// Written by gen.py from actionlint, Copyright (c) 2021 rhysd, MIT License. See LICENSE.', 'namespace actions', '',
       '/// Well-known actions, one a line: name, `i` or `o` when inputs or outputs are open, inputs, outputs.',
       '/// A required input ends in `!`, a deprecated one in `~` and the reason.', 'pub fn known_actions() -> str {', '    "\\n' + "\\n".join(esc(r).replace("\t", "\\t") for r in rows) + '\\n"', '}', '',
       '/// Versions of well-known actions that no longer run.', 'pub fn dead_actions() -> str { "\\n' + "\\n".join(old) + '\\n" }', '',
       '/// The activity types of each event, or none when the event is unknown.', 'pub fn event_types(event: str) -> Option<Vec<str>> {', '    match event {']
for name, types in hooks: out.append(f'        "{name}" => .Some([{", ".join(chr(34) + t + chr(34) for t in re.findall(S, types))}]),')
out += ['        _ => .None,', '    }', '}', '', 'pub struct Allowed { pub contexts: Vec<str>, pub functions: Vec<str> }', '',
        '/// What an expression may use at each place of a workflow.', 'pub fn allowed(place: str) -> Allowed {', '    match place {']
for keys, a, b in re.findall(r'case (.*?):\n\t\treturn \[\]string\{(.*?)\}, \[\]string\{(.*?)\}', avail, re.S):
    out.append(f'        {" | ".join(re.findall(chr(34) + "[^" + chr(34) + "]*" + chr(34), keys))} => Allowed {{ contexts: [{a}], functions: [{b}] }},')
out += ['        _ => Allowed { contexts: [], functions: [] },', '    }', '}', '', '/// The places where a function that is not allowed everywhere may be used.', 'pub fn special_places(function: str) -> Vec<str> {', '    match function {']
line = next(l for l in avail.split("\n") if l.startswith("var SpecialFunctionNames"))
for name, places in re.findall(S + r': \[\]string\{(.*?)\}', line):
    out.append(f'        "{name}" => [{places}],')
out += ['        _ => [],', '    }', '}', '', '/// The names of the IANA time zone database.', 'pub fn zones() -> str {']
import zoneinfo
out += ['    "\\n' + "\\n".join(sorted(z for z in zoneinfo.available_timezones() if z != "localtime")) + '\\n"', '}', '']
icons = re.search(r"var BrandingIcons = .*?\{\n(.*?)^\}", (src / "rule_action.go").read_text(), re.M | re.S)[1]
out += ["/// The icons an action can have.", 'pub fn brand_icons() -> str { " ' + " ".join(re.findall(S, icons)) + ' " }', ""]
pathlib.Path(__file__).with_name("data.blood").write_text("\n".join(out))
print(len(rows), "actions,", len(old), "outdated,", len(hooks), "events")
