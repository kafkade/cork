# cork: decisions and current state

Updated 2026-12-31. This records what the maintainer has decided. Recommendations
are not decisions; open questions are listed at the end.

## Product

cork is a free, open-source, privacy-first iPhone app that blocks distractions
and helps manage screen time: an alternative to Apple's Screen Time settings, in the
space of Opal, Jomo, and one sec, with a built-in focus (Pomodoro) timer. The
concept is in [docs/concept.md](docs/concept.md).

Stage: **building the alpha.** The Rust core, its UniFFI bindings, the `CorkKit` Swift
package, and CI exist ([#2](https://github.com/kafkade/cork/issues/2)), and the iPhone project builds a placeholder app with
four extension stubs ([#3](https://github.com/kafkade/cork/issues/3)); the device proof comes next ([#4](https://github.com/kafkade/cork/issues/4)).

## Decisions

- **Name:** **cork**, lowercase everywhere, "by kafkade": put a cork in it, stop
  something for now without throwing it away. Chosen after a twelve-round,
  three-model naming process ([docs/naming.md](docs/naming.md)); do not reopen
  naming unless the maintainer asks. App Store reservation and legal clearance
  remain unverified ([#44](https://github.com/kafkade/cork/issues/44), 1.0).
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
- **Bundle identifiers (2026-12-31):** `com.kafkade.cork`; extensions
  `com.kafkade.cork.monitor`, `.shield`, `.shield-action`, and `.report`; App Group
  `group.com.kafkade.cork`, on every target except the report extension. Permanent
  ([ADR 0008](docs/adr/0008-bundle-identifiers.md), accepted 2026-12-31).
- **Stack:** SwiftUI and Apple frameworks for the app and its extensions; a Rust core
  through UniFFI for domain logic, as in rook and brega
  ([ADR 0003](docs/adr/0003-rust-core-boundary.md)).
- **Licence (2026-12-31):** AGPL-3.0-only, with the kafkade
  [names policy](TRADEMARKS.md), as kafkade-core decided for every kafkade app
  (2026-12-26); [#34](https://github.com/kafkade/cork/issues/34). It was MIT before,
  with no release. Outside code isn't accepted until kafkade has a rule for it;
  material from elsewhere is listed in [THIRD_PARTY.md](THIRD_PARTY.md).
- **kafkade-core (2026-12-27):** cork uses kafkade-core for every common module
  standardised across kafkade apps, such as encrypted storage, backups, and sync.
  Session history is encrypted at rest through `kafkade-store`; the remaining storage
  questions are in [#22](https://github.com/kafkade/cork/issues/22), and
  [kafkade/kafkade-core#29](https://github.com/kafkade/kafkade-core/issues/29) adds cork to kafkade-core's roadmap.
- **Privacy:** no account, server, telemetry, or third-party SDKs; cork never
  transmits user data ([ADR 0004](docs/adr/0004-privacy-and-data.md)).
- **Repository operations:** agents never commit; [AGENTS.md](AGENTS.md#git-policy)
  says what they may do. They change issues and milestones only when the maintainer
  asks. The maintainer applies `github-infra/repos/cork`.
- **Workflow (2026-12-13):** spec-driven development with Spec Kit and the kafkade
  preset ([AGENTS.md](AGENTS.md#spec-driven-workflow)). The Alpha scope contract with
  requirement IDs is [docs/release-alpha.md](docs/release-alpha.md), approved on
  2026-12-27. Issues labelled `spec` go through a Spec Kit feature; stage tracking
  issues labelled `release` cut a release.
- **Brand:** follows the kafkade app system. On 2026-12-07 the maintainer chose the
  mark, the feed's scroll interrupted by the ember dot, on stone `#B7B5AC` (Flexoki
  base-300), the family's light neutral beside kento's sumi. The family rule now allows
  one dark and one light neutral. Since 2026-12-30 the mark is drawn in kafkade's
  private brand repository, and `brand/` keeps only the shipped files
  ([brand/brand-guidelines.md](brand/brand-guidelines.md)).

## Accepted ADRs

On 2026-12-07 the maintainer accepted ADRs 0001–0006: release stages, Screen Time as
the only iPhone blocking mechanism, the Rust core boundary, privacy and data, task
integrations, and rule precedence. Each stage in [docs/roadmap.md](docs/roadmap.md)
is a GitHub milestone with an ordered tracking issue. The current stage's is the
roadmap issue, Alpha [#26](https://github.com/kafkade/cork/issues/26) ("Roadmap: Alpha, daily driver"); then Beta [#52](https://github.com/kafkade/cork/issues/52),
1.0 [#53](https://github.com/kafkade/cork/issues/53), 2.0 [#54](https://github.com/kafkade/cork/issues/54), and 3.0 [#55](https://github.com/kafkade/cork/issues/55).

On 2026-12-14 the maintainer accepted [ADR 0007](docs/adr/0007-core-errors-and-panics.md):
every core export returns a `Result`, and a Rust panic makes the core unavailable for
the rest of the process instead of crashing the app.

On 2026-12-31 the maintainer accepted [ADR 0008](docs/adr/0008-bundle-identifiers.md):
the bundle identifiers and the App Group are permanent, and the report extension
stays out of the App Group.

The repository is public at `kafkade/cork`, managed by `github-infra/repos/cork`, with
`CI Pass` required on `main`.

## Open questions

1. Session history storage on kafkade-core: key policy, timing against
   kafkade-core's phases, iCloud and device backups, and where the storage code
   lives: [#22](https://github.com/kafkade/cork/issues/22).
2. Which macOS blocking mechanism to research for 2.0: [#24](https://github.com/kafkade/cork/issues/24).
3. The privacy promise in `PRODUCT.md` is draft copy, not approved, and waits for
   [#22](https://github.com/kafkade/cork/issues/22)'s backup decision: [#23](https://github.com/kafkade/cork/issues/23).
4. specs/001-core-swift-bridge: the proposed revision mapping every non-`CoreError`
   failure to `coreUnavailable` awaits approval; the hosted SC-003 check moved to
   [#30](https://github.com/kafkade/cork/issues/30).
