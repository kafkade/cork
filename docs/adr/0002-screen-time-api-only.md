# ADR 0002: Screen Time APIs are the only blocking mechanism on iPhone

Status: Accepted. Date: 2026-12-07.

## Context

On iPhone, apps can restrict other apps only through Apple's Screen Time APIs:
FamilyControls (authorization, pickers), ManagedSettings (shields), DeviceActivity
(schedules and monitoring), and their extensions. Alternatives such as VPN or DNS
filtering, MDM profiles, or Shortcuts automations are either outside the product's
privacy promise, need supervision, or act only after an app opens.

## Decision

Use FamilyControls with **individual** authorization, ManagedSettings shields for
apps, categories, and web domains, and DeviceActivity for schedules and session
ends. No VPN, content filter, MDM profile, or network traffic inspection. Shortcuts
automations may be documented as an optional extra, never required.

## Consequences

- Apple keeps app identities and usage figures from cork (opaque tokens), which
  supports the privacy promise.
- Users can revoke authorization or delete the app at any time; blocking is
  self-control, not enforcement.
- Distribution needs Apple's Family Controls approval for the app and each
  extension. Forks need their own approval.
- The Mac needs a separate decision (2.0).
