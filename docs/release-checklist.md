# Release checklist (task 10.4)

## Owner decisions

- **License:** MIT, confirmed by Shubham-N11 on 2026-11-22. `LICENSE` and the
  `pyproject.toml` license field must stay in agreement.
- No license claim beyond MIT is made for bundled third-party models; the
  hand-landmark model is downloaded separately and its redistribution terms are
  still unverified.

## GitHub repository settings

Apply in the repository web UI; the local clone cannot change them.

Status: applied on 2026-12-04. `main` requires the `windows` check and blocks
force pushes and deletions, so changes land through a PR with green CI.

- **Description:** Gesture-based PowerPoint control from a standard webcam
  (Windows).
- **Topics:** `aircue`, `computer-vision`, `mediapipe`, `powerpoint`,
  `gesture-recognition`, `windows`, `python`.
- **Default branch:** `main`.
- **Actions:** enabled. The `CI` workflow runs on pushes and pull requests.
- **Branch protection on `main`:** require the `windows` check to pass, block
  force pushes and branch deletion. Require a pull request once there is more
  than one contributor.
- **Issues:** enabled. Projects and wiki are optional.

## v0.1.0 release draft

Status: draft created on 2026-12-04; not published.

- **Title:** AirCue v0.1.0 (experimental pre-release).
- **Tag:** `v0.1.0` from `main` only after the acceptance report (task 10.5)
  exists.
- **Notes:** summarize only verified capabilities, link the README and the
  validation reports, and list unverified hardware/performance items explicitly.
- **Assets:** source archive only. Do not attach the hand-landmark model until
  its redistribution terms are confirmed.

Paste-ready notes:

```markdown
AirCue v0.1.0 — experimental pre-release for hands-free PowerPoint control from
a standard webcam.

Verified on one Windows 11 laptop with PowerPoint Home 2024:
- 12/12 real-camera smoke steps, including navigation, pointer, click, scroll,
  pause/resume, and exit.
- Tracking loss freezes output, times out to IDLE, and requires deliberate
  reactivation.
- 60-minute soak with no faults or orphan process.

Deferred by the owner for this release: representative Tier 1/Tier 2 hardware,
PowerPoint 2019/2021/Microsoft 365, five presenters across three environments,
Presenter View, extended displays, multiple monitors, UIPI, and lighting
conditions. These are not passes. Performance targets are not accepted; see the
acceptance report.

License: MIT. The hand-landmark model is downloaded separately and is not
redistributed.

Evidence: README, docs/acceptance-report.md, docs/presentation-integration.md,
docs/smoke-validation.md, docs/tracking-loss-validation.md,
docs/soak-validation.md, docs/hardware-validation.md.
```

## Final gates

1. Task 10.1 commands pass locally: `python -m pytest -q`,
   `python -m ruff check src tests`, `python -m mypy src`.
2. Task 10.2: `openspec validate establish-aircue-gesture-navigation --strict`.
3. Task 10.3: CI green on `main`.
4. Task 10.5: acceptance report maps every requirement to evidence.
5. Task 10.6: working tree clean and the commit history is the verified tree.
