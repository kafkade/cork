# Contributing to cork

cork is at the concept stage. Discussion of the concept, the roadmap, and the
proposed ADRs is welcome in issues. Please discuss changes to scope, privacy,
architecture, or what gets blocked before opening a pull request.

## Principles

Keep it on device, calm, and impossible to get stuck in. See
[AGENTS.md](AGENTS.md#product-constraints) for the constraints every change keeps.

## Pull requests

- Title in conventional-commit form: `feat(blocking): …`, `fix(focus): …`, `docs: …`.
- Fill in the pull request template, including how you verified the change.
- Add user-facing changes under `## [Unreleased]` in [CHANGELOG.md](CHANGELOG.md).
- Never include personal usage data, provisioning profiles, or signing material.

## Checks

```sh
npm ci --ignore-scripts --no-fund --no-audit
npm run lint:markdown
```
