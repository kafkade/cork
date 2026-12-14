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
- **Workflow (2026-12-13):** spec-driven development with Spec Kit and the kafkade
  preset ([AGENTS.md](AGENTS.md#spec-driven-workflow)). The Alpha scope contract with
  requirement IDs is [docs/release-alpha.md](docs/release-alpha.md), a draft awaiting
  approval.
- **Brand:** follows the kafkade app system. On 2026-12-07 the maintainer chose the
  mark, the feed's scroll interrupted by the ember dot, on stone `#B7B5AC` (Flexoki
  base-300), the family's light neutral beside kento's sumi
  ([brand/brand-guidelines.md](brand/brand-guidelines.md); rounds in
  [brand/explorations/](brand/explorations/README.md)). This needs the family rule
  amended in `kafkade/brand` to allow one dark and one light neutral.

## Accepted ADRs

On 2026-12-07 the maintainer accepted ADRs 0001–0006: release stages, Screen Time as
the only iPhone blocking mechanism, the Rust core boundary, privacy and data, task
integrations, and rule precedence. The stages in [docs/roadmap.md](docs/roadmap.md)
become GitHub milestones; until they exist, the roadmap file is the plan.

On 2026-12-14 the maintainer accepted [ADR 0007](docs/adr/0007-core-errors-and-panics.md):
every core export returns a `Result`, and a Rust panic makes the core unavailable for
the rest of the process instead of crashing the app.

The repository is public at `kafkade/cork`, managed by `github-infra/repos/cork`, with
`CI Pass` required on `main`.

## Open questions

1. Bundle identifier (`com.kafkade.cork` proposed; permanent once chosen), decided in
   [#3](https://github.com/kafkade/cork/issues/3).
2. Encrypting local history at rest (SQLCipher as in rook, or OS file protection
   only, given the store holds no app names, only opaque tokens): [#22](https://github.com/kafkade/cork/issues/22).
3. Which macOS blocking mechanism to research for 2.0: [#24](https://github.com/kafkade/cork/issues/24).
4. The privacy promise in `PRODUCT.md` is draft copy, not approved: [#23](https://github.com/kafkade/cork/issues/23).
