# ADR 0006: Rules, stores, and precedence

Status: Proposed. Date: 2026-12-07.

## Context

Sessions, schedules, and pauses can overlap. ManagedSettings combines every store
and the most restrictive setting wins, so one store cannot lift another store's
shield. Monitor callbacks can arrive late or out of order.

## Decision

- Each **rule** (a session, each schedule) owns one named `ManagedSettingsStore`.
  Ending a rule clears only its store.
- A **pass** is not a store. It is an expiring input to the policy compiler, which
  recomputes each eligible rule's store without the passed app's shield. Rules that
  don't allow passes are untouched. In alpha, passes apply only to apps shielded by
  an explicit app token; apps shielded only through a category are block-only,
  because a category shield action gives cork a category token, not the app's.
- **Precompiled timeline.** For every transition the monitor may have to perform
  without the app (session end, pass expiry, supported Pomodoro phase changes), the
  app publishes the exact store contents in the snapshot with the time window in
  which each is valid. A callback is only a wake-up: the monitor applies the state
  valid **now**, never the state its own event was scheduled for, so duplicate, late,
  reversed, or missed callbacks converge.
- Every compiled rule has a **generation**, and its monitored activity names include
  it. Snapshot reads and store writes are serialized across processes with a file
  lock in the App Group. A callback applies only if its generation matches the
  snapshot under the lock, so a stale callback can't change a newer rule.
- **Stop all** is crash-safe and idempotent. Under the lock it persists a stopped
  snapshot with a new generation and a **cleanup-pending** list of every store, then
  clears those stores, then stops monitoring every activity, then marks cleanup
  done. If cork is killed part-way, the app on launch and the monitor on any
  remaining callback finish the pending cleanup first.
- Monitored activities are capped at 20; the app refuses new rules beyond the
  budget with a clear message.

## Consequences

Passes require recompiling and rewriting several stores, and the snapshot grows with
every precompiled state; both are acceptable at these sizes. Re-shielding after a pass while the app isn't running must be proven
on device before passes ship (alpha spike).
