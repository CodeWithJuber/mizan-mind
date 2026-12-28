# Security policy

mizan-mind is primarily text loaded into AI assistants. Its main security risk is an instruction change that steers every assistant which loads it. Package metadata and generated adapters also deserve review because users may install them into agent-capable hosts.

## What to report privately

- Text in a skill, reference, prompt, command, or generated adapter that would make an assistant ignore authority, leak data, run unrelated commands, or contact outside services.
- A link that now leads to malicious, phishing, or unrelated content.
- Anything in build scripts, tests, package files, or workflows that could execute untrusted code, expose credentials, create unsafe archive paths, or silently broaden permissions.
- A host manifest or command that requests capabilities beyond its documented purpose.

Report through GitHub's private reporting: open the repository's **Security** tab and choose **Report a vulnerability**. Do not open a public issue for a sensitive report.

## What to report publicly

A wrong source, wrong grade, weak analogy, routing defect without a security impact, or ordinary broken link can use the appropriate public issue template.

## For users and reviewers

Read a skill before installing it, from this project or any other. This repository installs no MCP server, credentials, hooks, background process, durable-memory service, global permission, or model download. Its skill and prompts contain no scripts that run inside the assistant.

The Python scripts run only when a user or CI starts them. These commands use the network:

- `scripts/build.py schema` downloads the official Agent Plugins 1.0.0 schema over HTTPS and compares it with a recorded hash.
- `scripts/collect.py` sends prompts to a model service on the same computer, and to no other address.
- `experiments/harness.py` sends the test questions and prompts to the model you name. That can be a hosted service, under your own account.
- `experiments/ask_signals.py` sends the test requests to a hosted model through the Claude Code command line, under your own account.

All other commands work offline.

## How packages are built

`build.py zip` packages a fixed list of files. The build stops if:

- the skill, command or guide image folder holds a file that is not on the list, or lacks one that is;
- any packaged file, or a folder on the way to it, is a symlink;
- a ZIP entry has an unsafe name, such as an absolute path or one with `..`.

The same sources give the same ZIP bytes. `SHA256SUMS` holds the hash of each ZIP. `provenance.json` holds the version, the source commit, whether the checkout had uncommitted changes, and the same hashes. A hash shows whether a file changed after the list was made. It does not show who made the file, and the build does not judge what the text says.

## Supported versions

No release has been published yet. There is no Git tag and no GitHub release, so any ZIP offered elsewhere did not come from this project's releases. Until the first release, fixes go to the `main` branch and only the current `main` is supported.

When a release is published, its workflow is set up to attach both ZIPs, `SHA256SUMS` and `provenance.json`, and to create a GitHub build attestation. You could then check a download with `sha256sum --check SHA256SUMS` and `gh attestation verify FILE --repo CodeWithJuber/mizan-mind`. This has not run for a real release yet.

Confirmed security fixes should be recorded in [CHANGELOG.md](CHANGELOG.md) without exposing exploit-sensitive details before users can update.
