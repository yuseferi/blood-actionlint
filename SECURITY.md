# Security

Please report security problems privately, through [GitHub's private reporting form](https://github.com/yuseferi/blood-actionlint/security/advisories/new), not in a public issue. Only the latest version on `main` gets fixes.

## Known limits

- `blood-actionlint` reads workflow files, the local actions and workflows they name, and its configuration. It never runs what is in them and does not use the network.
- A local action or workflow is looked up by the path in `uses:`. A path with `..` in it can lead to a file outside the repository, parts of which can then show up in messages.
- YAML aliases that repeat each other many times take a lot of time and memory. Set a time limit when you check files from strangers.
- No findings does not mean that a workflow is safe. It warns about some text from strangers in scripts, not about every kind of attack.
