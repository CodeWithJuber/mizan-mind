# Security policy

mizan-mind is mostly text: a skill file that people load into AI assistants. That makes its main risk different from ordinary software. A harmful change to the instructions could steer every assistant that loads it.

## What to report privately

- Text in `SKILL.md` or the lite prompt that would make an assistant ignore its user, leak data, run commands, or contact outside services.
- A link in the Basis section that now leads to malicious, phishing or unrelated content.
- Anything in the scripts or workflows that could run untrusted code or expose credentials.

Report these through GitHub's private reporting: open the **Security** tab of this repository and choose **Report a vulnerability**. Please do not open a public issue for them.

## What to report publicly

A wrong source, a wrong grade, or a weak fit is not a security problem. Open a [source correction](https://github.com/CodeWithJuber/mizan-mind/issues/new?template=source-correction.yml) instead.

## What to expect

You will get a reply within 7 days. Confirmed problems are fixed on the `main` branch and noted in [CHANGELOG.md](CHANGELOG.md). Only the latest release is supported.

## For users

Read a skill before you install it, from this project or any other. This one contains no scripts that run in your assistant. The only code is `scripts/build.py`, which builds and checks the files and runs on your machine only when you run it.
