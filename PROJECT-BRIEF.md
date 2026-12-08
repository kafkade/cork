# cork: decisions and current state

Updated 2026-12-07. This records what the maintainer has decided. Recommendations
are not decisions; open questions are listed at the end.

## Product

cork is a free, open-source, privacy-first iPhone app that blocks distractions
and helps manage screen time: an alternative to Apple's Screen Time settings, in the
space of Opal, Jomo, and one sec, with a built-in focus (Pomodoro) timer. The
concept is in [docs/concept.md](docs/concept.md).

Stage: **concept**. There is no app code yet.

## Decisions (2026-12-07)

- **Name:** **cork**, lowercase everywhere, "by kafkade": put a cork in it, stop
  something for now without throwing it away. Chosen after a twelve-round,
  three-model naming process ([docs/naming.md](docs/naming.md)); do not reopen
  naming unless the maintainer asks. App Store reservation and legal clearance
  remain unverified.
- **Platforms:** iPhone first. macOS is a later stage with its own blocking
  mechanism, because Apple's Screen Time APIs do not work for third-party apps on
  the Mac.
- **Alpha audience:** the maintainer's own iPhone, development signing. The Family
  Controls distribution entitlement is requested in parallel; TestFlight and the App
  Store wait for Apple's approval.
- **Alpha features:** focus sessions, schedules, a pause before opening a chosen app
  (one sec–style), Pomodoro cycles that block during work, and an on-device usage
  report. Not in alpha: daily time limits, strict mode, task links.
- **Focus and brega:** cork has its own focus timer, which blocks during
  sessions. Tasks are optional and arrive later from brega, Apple Reminders, Things,
  or TickTick. brega already credits task focus time, so linked time needs a single
  owner before task links ship ([ADR 0005](docs/adr/0005-task-integrations.md)).
- **Stack:** SwiftUI and Apple frameworks for the app and its extensions; a Rust core
  through UniFFI for domain logic, as in rook and brega
  ([ADR 0003](docs/adr/0003-rust-core-boundary.md)).
- **License:** MIT.
- **Privacy:** no account, server, telemetry, or third-party SDKs; cork never
  transmits user data ([ADR 0004](docs/adr/0004-privacy-and-data.md)).
- **Repository operations:** agents prepare files only. The maintainer creates
  `kafkade/cork`, pushes, and applies `github-infra/repos/cork`.
- **Brand:** follows the kafkade app system. Colours beyond the registry's
  candidates are being explored.

## Proposed, awaiting approval

ADRs 0001–0006 are **Proposed**: release stages, Screen Time as the only iPhone
blocking mechanism, the Rust core boundary, privacy and data, task integrations, and
rule precedence. The roadmap in [docs/roadmap.md](docs/roadmap.md) is a draft until
ADR 0001 is accepted and its milestones exist on GitHub.

## Open questions

1. Mark and tile colour (logo concept round 1 is in `brand/explorations/`).
2. Bundle identifier (`com.kafkade.cork` proposed; permanent once chosen).
3. Encrypting local history at rest (SQLCipher as in rook, or OS file protection
   only, given the store holds no app names, only opaque tokens).
4. Which macOS blocking mechanism to research for 2.0.
5. The privacy promise in `PRODUCT.md` is draft copy, not approved.
