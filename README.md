# blood-actionlint

[![BloodPkg](https://bloodpkg.org/badge/yuseferi/blood-actionlint.svg)](https://bloodpkg.org/pkg/yuseferi/blood-actionlint/)

Checks GitHub Actions workflow files. A port of [actionlint](https://github.com/rhysd/actionlint) by [@rhysd](https://github.com/rhysd) to [Blood](https://github.com/anomalyco/blood).

```console
$ blood-actionlint
.github/workflows/ci.yml:6:15: the runner of "actions/checkout@v2" action is too old to run on GitHub Actions. update the action's version to fix this issue [action]
  |
6 |       - uses: actions/checkout@v2
  |               ^~~~~~~~~~~~~~~~~~~
.github/workflows/ci.yml:7:23: property "nope" is not defined in object type {} [expression]
  |
7 |       - run: echo ${{ matrix.nope }}
  |                       ^~~~~~~~~~~
```

It has actionlint's checks for workflow structure, `${{ }}` expressions and their types, text from strangers in scripts, the inputs of well-known and local actions, reusable workflows, runner labels, `needs`, cron lines, filters and permissions. [actionlint's documentation](https://github.com/rhysd/actionlint/blob/main/docs/checks.md) explains them all.

**It does not run ShellCheck or pyflakes** on your `run:` scripts, which actionlint does when they are installed. If you rely on those, keep using actionlint.

## Build

Needs Blood 0.0.22.

```sh
git clone https://github.com/yuseferi/blood-actionlint && cd blood-actionlint
blood pkg fetch
blood build -o blood-actionlint
```

## Use

```sh
blood-actionlint                 # every file in .github/workflows
blood-actionlint a.yml b.yml
blood-actionlint - < a.yml
```

| Option | Meaning |
|---|---|
| `--ignore REGEX` | Leave out problems whose message matches; repeat for more |
| `--config-file FILE` | Configuration file (default: `.github/actionlint.yaml`) |
| `--oneline` | Leave out the source lines |
| `--json` | Print the results as JSON |

It exits 1 when it finds something, and 2 when a file cannot be read. An existing `.github/actionlint.yaml` works as it is: `self-hosted-runner.labels`, `config-variables` and `paths`.

## Compared with actionlint

I collected 1,661 public workflow files from GitHub, one per repository (`sources.txt` lists them), and compared the results with actionlint 1.7.12, with ShellCheck and pyflakes off. A problem counts as the same when its line, column, kind and full message are the same. I kept half of the files back until the port was done:

| Files | Same result | Same problems | Only blood-actionlint | Only actionlint |
|---|---|---|---|---|
| 831 used while writing | 831 | 1090 | 0 | 0 |
| 830 kept back | 828 | 1067 | 17 | 17 |

- The two kept-back files that differed showed the same problems at the same places, but listed property names in another order in the message. That is fixed, and all 1,661 files now give the same result.
- The files were checked one at a time, without the rest of their repositories. Local actions, reusable workflows and configuration are covered by actionlint's own test projects instead: 27 of 30 give the same result, and the other three differ in how they describe a broken `action.yml` or workflow.
- For syntax errors in the YAML itself, I only compared that both report one. The place and the text can differ.
- Known differences: recursive YAML aliases, the end of the message for broken JSON in `fromJSON()`, and `? ` keys and some text after the end of a document, which are refused here.
- It is slower: about 0.5 s for all 1,661 files on an Apple silicon Mac, against 0.2 s. actionlint uses all cores, this uses one.
- `compare.py` repeats this on a folder of your own.

Not ported: `-format` templates, `-init-config` and colors.

## Tests

```sh
blood test
python3 e2e.py ./blood-actionlint
```

`data.blood` holds the tables of actions, events and contexts. `gen.py` writes it from a checkout of actionlint.

Written with AI assistance. MIT licensed. The checks, messages and tables come from actionlint, Copyright (c) 2021 rhysd, also MIT. This is an independent port, not made or endorsed by its author.
