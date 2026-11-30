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

The Python build and unit tests run only when a user or CI invokes them. The optional `schema` command fetches the official Agent Plugins 1.0.0 schema over HTTPS; offline generation and checks do not require network access. Release archives are built from explicit file lists and checked for unsafe paths.

Only the latest release is supported. Confirmed security fixes should be recorded in [CHANGELOG.md](CHANGELOG.md) without exposing exploit-sensitive details before users can update.
