# ADR 0005: Task integrations

Status: Accepted. Date: 2026-12-07. Target: Beta.

## Context

Focus sessions can be tied to a task from brega, Apple Reminders, Things, or
TickTick. brega already records focus time against its tasks and writes a linked
time block (brega `docs/release-v1.md`, J3 and R-05). TickTick's public API needs an
account and network access; Things exposes Shortcuts actions and a URL scheme.

## Decision

- **Reminders:** EventKit, on device.
- **brega, Things, TickTick:** an App Intent, "Start focus for task", taking a title,
  an optional external link, and a source. Their Shortcuts actions or URL schemes
  call it. No network APIs, no accounts, no OAuth.
- **One owner for credited time.** When a session is linked to a brega task, brega
  remains the owner of credited time; cork records its own session history and
  passes a shared session ID so completion is recorded once. The exact handoff is
  designed with brega before links ship.
- Alpha history is local and unlinked.
