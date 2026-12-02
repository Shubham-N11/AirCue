"""Static pose classifiers. They return booleans and never emit events or commands."""

from __future__ import annotations

import math

from aircue.vision.geometry import joint_angle_deg, usable_landmarks
from aircue.vision.types import (
    INDEX_MCP,
    INDEX_PIP,
    INDEX_TIP,
    MIDDLE_MCP,
    MIDDLE_TIP,
    PINKY_MCP,
    PINKY_TIP,
    RING_MCP,
    RING_TIP,
    THUMB_MCP,
    THUMB_TIP,
    HandRecord,
)

_OPEN_PALM = (True, True, True, True, True)
_FIST = (False, False, False, False, False)
_PEACE = (False, True, True, False, False)
_SHAKA = (True, False, False, False, True)
_THUMBS_UP = (True, False, False, False, False)
_POINTER = (True, True, False, False, False)
# Pointing bends the PIP joint more than the synthetic straight pose assumes.
_POINTER_INDEX_TOLERANCE_DEG = 15.0
# Foreshortening can collapse the 2D angle below 50 degrees; the 3D PIP angle holds.
_POINTER_INDEX_3D_MIN_DEG = 100.0
# A far hand's joint angles are noisy. A curled finger's tip cannot project
# farther from its MCP than its 3D distance, so a large 2D reach means the
# finger is genuinely extended. Units are palm scales.
_FINGER_REACH_THRESHOLD = 0.95


def is_fist(hand: HandRecord) -> bool:
    return _matches(hand, _FIST)


def is_open_palm(hand: HandRecord) -> bool:
    return _matches(hand, _OPEN_PALM)


def is_peace(hand: HandRecord) -> bool:
    # A natural peace sign often leaves the thumb out; the thumb does not
    # decide the pose.
    extensions = hand.features.finger_extension
    if len(extensions) != len(_PEACE):
        return False
    _, index, middle, ring, little = extensions
    return index is True and middle is True and ring is False and little is False


def is_shaka(hand: HandRecord) -> bool:
    return _matches(hand, _SHAKA)


def is_thumbs_up(hand: HandRecord) -> bool:
    # World-landmark angles see a curled finger even when the screen-space
    # projection reads it as straight; orientation no longer changes the shape.
    # A real thumbs-up often leaves the index finger partly extended, so only
    # the middle, ring, and little fingers must be curled.
    if hand.features.finger_extension_3d:
        extensions = hand.features.finger_extension_3d
        if not (
            len(extensions) == len(_THUMBS_UP)
            and extensions[0] is True
            and all(extensions[index] is False for index in (2, 3, 4))
        ):
            return False
        # The 3D angle is noisy for a small, far hand and can read an extended
        # finger as curled. A curled finger cannot project a long 2D reach.
        curled = (
            (MIDDLE_MCP, MIDDLE_TIP),
            (RING_MCP, RING_TIP),
            (PINKY_MCP, PINKY_TIP),
        )
        return all(
            (reach := _finger_reach(hand, mcp, tip)) is None or reach < _FINGER_REACH_THRESHOLD
            for mcp, tip in curled
        )
    return _matches(hand, _THUMBS_UP) and _thumb_points_up(hand)


def is_pinch(hand: HandRecord, close_threshold: float = 0.22) -> bool:
    distance = hand.features.pinch_distance
    return distance is not None and distance < close_threshold


def is_pointer_pose(
    hand: HandRecord,
    min_separation: float = 0.40,
    extended_angle_deg: float = 160.0,
    require_index: bool = True,
) -> bool:
    distance = hand.features.pinch_distance
    if distance is None or distance <= min_separation:
        return False
    extensions = hand.features.finger_extension
    if len(extensions) != len(_POINTER):
        return False
    thumb, _, middle, ring, little = extensions
    return (
        thumb is True
        and middle is False
        and ring is False
        and little is False
        and (not require_index or _index_points(hand, extended_angle_deg))
    )


def _index_points(hand: HandRecord, extended_angle_deg: float) -> bool:
    usable = usable_landmarks(hand.landmarks, hand.valid)
    mcp = usable.get(INDEX_MCP)
    pip = usable.get(INDEX_PIP)
    tip = usable.get(INDEX_TIP)
    if mcp is None or pip is None or tip is None:
        return False
    if hand.features.index_angle_3d_deg is not None:
        return hand.features.index_angle_3d_deg >= _POINTER_INDEX_3D_MIN_DEG
    threshold = extended_angle_deg - _POINTER_INDEX_TOLERANCE_DEG
    return joint_angle_deg(pip, mcp, tip) >= threshold


def _finger_reach(hand: HandRecord, mcp_index: int, tip_index: int) -> float | None:
    usable = usable_landmarks(hand.landmarks, hand.valid)
    mcp = usable.get(mcp_index)
    tip = usable.get(tip_index)
    scale = hand.features.palm_scale
    if mcp is None or tip is None or scale is None or scale <= 0:
        return None
    return math.hypot(tip.x - mcp.x, tip.y - mcp.y) / scale


def _matches(hand: HandRecord, pattern: tuple[bool, ...]) -> bool:
    return _matches_extensions(hand.features.finger_extension, pattern)


def _matches_extensions(extensions: tuple[bool | None, ...], pattern: tuple[bool, ...]) -> bool:
    if len(extensions) != len(pattern):
        return False
    return all(extended is expected for extended, expected in zip(extensions, pattern, strict=True))


def _thumb_points_up(hand: HandRecord) -> bool:
    usable = usable_landmarks(hand.landmarks, hand.valid)
    mcp = usable.get(THUMB_MCP)
    tip = usable.get(THUMB_TIP)
    if mcp is None or tip is None:
        return False
    dx = tip.x - mcp.x
    dy = tip.y - mcp.y
    return dy < 0 and abs(dx) <= abs(dy) + 1e-9
