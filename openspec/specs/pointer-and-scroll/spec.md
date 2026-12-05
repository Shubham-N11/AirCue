# pointer-and-scroll Specification

## Purpose
Map tracked hand movement into stable cursor motion, immediate click semantics, and scroll behavior on the active target's display.

## Requirements

### Requirement: Pointer coordinate mapping

While in POINTER_MODE, the system SHALL map the valid pointer source's normalized position to the bounds of the monitor containing the identified foreground target, preserving aspect ratio and applying a configurable sensitivity. The horizontal axis SHALL be mirrored to the user's left-to-right view. It SHALL NOT default to the primary monitor when the target is elsewhere.

#### Scenario: Extended-display slideshow

- **WHEN** the slideshow is on a secondary monitor and pointer mode is active
- **THEN** the cursor traverses that monitor's bounds

#### Scenario: Desktop app on another monitor

- **WHEN** the foreground desktop app is on a secondary monitor and pointer mode is active
- **THEN** the cursor traverses that app's monitor bounds

#### Scenario: Different display resolutions

- **WHEN** the same normalized pointer position is used on a 1280x720 and a 1920x1080 target monitor
- **THEN** the cursor lands at the corresponding proportional location

#### Scenario: Ambiguous monitor target

- **WHEN** the active target's monitor cannot be identified confidently
- **THEN** no pointer movement is emitted

### Requirement: Neutral region

The system SHALL define a neutral region and configurable active range so small hand movements near the neutral pose do not move the cursor.

#### Scenario: Movement inside neutral region

- **WHEN** the pointer source stays within the neutral region
- **THEN** the cursor does not move

### Requirement: Cursor stabilization

The system SHALL apply adaptive smoothing and a configurable dead zone that reduce cursor jitter without adding more than the configured maximum latency.

#### Scenario: Stationary hand

- **WHEN** the hand is held stationary within tracking noise
- **THEN** cursor jitter remains within the configured pixel tolerance

#### Scenario: Deliberate fast movement

- **WHEN** the hand moves rapidly across the active range
- **THEN** the cursor follows without exceeding the configured smoothing latency

### Requirement: Pointer freeze on loss

When the pointer source is lost or invalid for two consecutive frames, the system SHALL freeze the cursor at its last valid position and SHALL resume from that position without a jump when tracking returns and gestures re-arm. A single frame with an invalid index fingertip is detection noise and SHALL NOT freeze the cursor.

#### Scenario: Temporary pointer loss

- **WHEN** the pointer source disappears for a short interval
- **THEN** the cursor remains at its last valid position

#### Scenario: Pointer reacquisition

- **WHEN** tracking returns after a brief loss
- **THEN** cursor movement resumes from the frozen position without teleporting

### Requirement: Pointer movement preconditions

Pointer movement SHALL be emitted only in POINTER_MODE, after the pointer pose has acquired tracking in that visit, with a valid index-fingertip landmark, a valid target capability, and no pinch in progress (from the pinch approach through re-arm). Once acquired, a change in finger pose alone SHALL NOT stop pointer movement. Pointer movement alone SHALL NOT produce a click, mode change, or scroll.

#### Scenario: Valid movement

- **WHEN** the pointer pose moves in POINTER_MODE with the pinch cycle armed
- **THEN** cursor movement is emitted

#### Scenario: Movement during pinch

- **WHEN** the thumb and index close toward a pinch, including a fast fingertip drift before the pointer-pose separation is reached, or a pinch cycle is engaged, including its release and re-arm phases
- **THEN** pointer movement is suppressed until the hand re-arms, so the click stays anchored where the hand pointed

#### Scenario: Movement cannot click

- **WHEN** the pointer pose moves without a pinch cycle
- **THEN** no click is emitted

### Requirement: Immediate click dispatch

A valid pinch release in POINTER_MODE SHALL dispatch exactly one single click immediately after the 100 ms release confirmation. There SHALL be no arbitration window and no pending click. The pointer SHALL stay frozen for the rest of the pinch cycle, so the hand opening cannot drift the cursor before or after the click. Two valid releases SHALL produce two single clicks, never a double-click; double-click recognition is deferred for this version.

#### Scenario: Single click

- **WHEN** one click candidate occurs in POINTER_MODE
- **THEN** exactly one single click is dispatched after release confirmation

#### Scenario: Two releases are two clicks

- **WHEN** two click candidates occur in quick succession
- **THEN** exactly two single clicks are dispatched, one per release

#### Scenario: No double-click gesture

- **WHEN** any pinch release occurs in POINTER_MODE
- **THEN** no double-click is dispatched

#### Scenario: Pointer resumes after re-arm

- **WHEN** a click is dispatched and the hand then opens past the re-arm threshold for the confirmation window
- **THEN** pointer movement resumes with no pending click state

### Requirement: Pinch click cycle

Clicks SHALL use the pinch initiation, release, and re-arm thresholds defined by gesture-recognition. A click candidate SHALL require a confirmed close, a confirmed release before the long-pinch threshold, and a fully re-armed pinch cycle. A continuous pinch SHALL NOT produce repeated clicks.

#### Scenario: Confirmed click

- **WHEN** a pinch closes, releases, and the cycle re-arms
- **THEN** one click candidate may be produced

#### Scenario: Held pinch

- **WHEN** a pinch remains closed without release
- **THEN** no click is emitted

#### Scenario: Entry pinch

- **WHEN** a pinch is consumed to enter POINTER_MODE
- **THEN** that pinch cycle produces no click

### Requirement: Long pinch priority

A long pinch SHALL exit POINTER_MODE before any click is dispatched and SHALL suppress the click that would otherwise occur on release.

#### Scenario: Long pinch suppresses its release

- **WHEN** a pinch remains closed for 700 ms in POINTER_MODE
- **THEN** POINTER_MODE exits and its release produces no click

#### Scenario: Release after long pinch

- **WHEN** a long pinch is released after the threshold
- **THEN** no click is dispatched

### Requirement: Click capability and focus gating

A click SHALL be dispatched only when the target reports pointer capability, the application is in POINTER_MODE, and the target is foreground. Otherwise the click SHALL be rejected.

#### Scenario: Presenter View click

- **WHEN** a click candidate is produced with a PRESENTER_VIEW target
- **THEN** no click is dispatched

#### Scenario: Desktop click

- **WHEN** a click candidate is produced with a DESKTOP target in the foreground
- **THEN** one click is dispatched at the current cursor position

#### Scenario: Click without focus

- **WHEN** a click candidate is produced while no foreground target is available
- **THEN** no click is dispatched

### Requirement: Scroll activation

Scroll output SHALL be available only in SCROLL_MODE with a target that reports pointer capability. Entering or leaving scroll mode SHALL NOT emit scroll events by itself.

#### Scenario: Enter scroll mode

- **WHEN** SCROLL_MODE is entered
- **THEN** no scroll event is emitted until deliberate hand movement occurs

#### Scenario: Scroll outside scroll mode

- **WHEN** vertical hand movement occurs in ACTIVE
- **THEN** no scroll event is emitted

#### Scenario: Scroll in Presenter View

- **WHEN** SCROLL_MODE is requested with a PRESENTER_VIEW target
- **THEN** the mode entry is rejected

#### Scenario: Scroll on the desktop

- **WHEN** SCROLL_MODE is active with a DESKTOP target
- **THEN** wheel input is emitted to the foreground app

### Requirement: Scroll mapping

In SCROLL_MODE, vertical displacement of the tracked hand from its neutral position SHALL map to mouse-wheel scrolling with configurable direction and speed, subject to a dead zone and maximum rate.

#### Scenario: Upward scroll

- **WHEN** the hand moves upward beyond the scroll dead zone
- **THEN** the system emits upward wheel events at a rate proportional to displacement up to the configured maximum

#### Scenario: Scroll dead zone

- **WHEN** the hand remains within the scroll dead zone
- **THEN** no scroll events are emitted

### Requirement: Scroll stop

Scrolling SHALL stop when the hand returns to the scroll dead zone, leaves SCROLL_MODE, is lost, or no foreground target is available.

#### Scenario: Hand lost during scroll

- **WHEN** the tracked hand disappears while scrolling
- **THEN** scroll emission stops immediately

#### Scenario: Mode exit during scroll

- **WHEN** SCROLL_MODE is exited
- **THEN** no further scroll events are emitted

#### Scenario: Focus lost during scroll

- **WHEN** the foreground target disappears while scrolling
- **THEN** scroll emission stops immediately
