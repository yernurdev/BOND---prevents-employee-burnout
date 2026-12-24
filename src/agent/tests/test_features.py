import math

import pytest

from bond_agent.events import KeyClass, KeyStroke, MouseAction, MouseEvent
from bond_agent.features import MeanVar, compute_features

START = 1_700_000_100.0  # a multiple of 300
WINDOW = 300


def stroke(at, dwell=0.1, key_class=KeyClass.OTHER):
    return KeyStroke(START + at, START + at + dwell, key_class)


def move(at, x, y=0.0):
    return MouseEvent(START + at, MouseAction.MOVE, x, y)


def features(events):
    return compute_features(events, START, WINDOW)


def path(points, step_s=0.05):
    return features([move(i * step_s, x, y) for i, (x, y) in enumerate(points)])


def test_input_intensity():
    """Acceptance test of FR-02: 300 presses and 600 moves in one window."""
    events = [stroke(i) for i in range(300)] + [move(i / 2, i) for i in range(600)]
    result = features(events)
    assert result.keys_per_min == 60
    assert result.mouse_events_per_min == 120
    assert result.active_seconds == 300


def test_typing_features():
    """Acceptance test of FR-03: dwell 100 ms, flight 200 ms, 10 % corrections."""
    result = features(
        [
            stroke(i * 0.3, 0.1, KeyClass.CORRECTION if i % 10 == 0 else KeyClass.OTHER)
            for i in range(500)
        ]
    )
    assert result.dwell_ms.mean == pytest.approx(100, abs=0.1)
    assert result.flight_ms.mean == pytest.approx(200, abs=0.1)
    assert result.correction_rate == 0.1


def test_variance():
    result = features([stroke(0, 0.1), stroke(1, 0.2), stroke(2, 0.3)])
    assert result.dwell_ms == MeanVar(200.0, 6666.7)


@pytest.mark.parametrize(("active", "insufficient"), [(10, True), (29, True), (30, False)])
def test_little_activity_is_insufficient(active, insufficient):
    """Acceptance test of FR-10."""
    result = features([stroke(i) for i in range(active)])
    assert result.active_seconds == active
    assert result.insufficient is insufficient


def test_several_events_in_one_second_count_as_one_active_second():
    assert features([stroke(5.0), stroke(5.3), move(5.6, 1)]).active_seconds == 1


def test_key_pressed_before_the_window_does_not_add_a_second():
    result = features([stroke(-0.5, dwell=1.8)])  # released in second 1
    assert result.active_seconds == 1


def test_no_events():
    result = features([])
    assert result.active_seconds == 0
    assert result.insufficient
    assert result.dwell_ms is None
    assert result.flight_ms is None
    assert result.correction_rate == 0
    assert result.mouse_speed_px_s == 0


def test_one_key_has_dwell_but_no_flight():
    result = features([stroke(0)])
    assert result.dwell_ms.mean == 100
    assert result.flight_ms is None


def test_pause_is_not_flight_time():
    result = features([stroke(0), stroke(0.3), stroke(60)])
    assert result.flight_ms.mean == pytest.approx(200, abs=0.1)


def test_overlapping_keys_have_zero_flight():
    assert features([stroke(0, 0.2), stroke(0.1, 0.2)]).flight_ms.mean == 0


def test_long_held_key_is_counted_but_not_in_dwell():
    result = features([stroke(0, 0.1), stroke(1, 10)])
    assert result.keys_per_min == 0.4
    assert result.dwell_ms.mean == 100


def test_order_of_events_does_not_matter():
    events = [stroke(i * 0.3) for i in range(50)] + [move(i * 0.1, i * 7) for i in range(50)]
    assert features(events) == features(events[::-1])


def test_mouse_speed_ignores_the_time_the_mouse_stands_still():
    first = [move(i * 0.1, i * 40) for i in range(11)]  # 400 px in 1 s
    second = [move(100 + i * 0.1, i * 40) for i in range(11)]
    assert features(first + second).mouse_speed_px_s == pytest.approx(400, abs=0.1)


def test_direction_changes_on_a_square():
    side = range(0, 100, 10)
    square = (
        [(x, 0) for x in side]
        + [(100, y) for y in side]
        + [(100 - x, 100) for x in side]
        + [(0, 100 - y) for y in side]
    )
    assert path(square).mouse_direction_changes == 3


def test_back_and_forth_counts_every_turn():
    assert path([(0, 0), (50, 0), (0, 0), (50, 0), (0, 0)]).mouse_direction_changes == 3


def test_smooth_curve_and_tremor_are_not_direction_changes():
    circle = [
        (200 * math.cos(math.radians(a)), 200 * math.sin(math.radians(a))) for a in range(0, 360, 5)
    ]
    assert path(circle).mouse_direction_changes == 0
    assert path([(100 + i % 2, 100) for i in range(50)]).mouse_direction_changes == 0


def test_new_movement_after_a_pause_is_not_a_turn():
    events = [move(0, 0), move(0.1, 50), move(5, 50), move(5.1, 0)]
    assert features(events).mouse_direction_changes == 0


def test_to_dict_uses_utc_time_and_schema_names():
    data = features([stroke(0), stroke(0.3)]).to_dict()
    assert data["start"] == "2023-11-14T22:15:00Z"
    assert data["dwell_ms"] == {"mean": 100.0, "var": 0.0}


def test_cursor_jump_is_not_movement():
    """Remote desktop and some apps move the cursor across the screen at once."""
    before = [move(i * 0.01, i * 4) for i in range(11)]  # 400 px/s
    after = [move(0.11 + i * 0.01, 3000 - i * 4) for i in range(11)]
    result = features(before + after)
    assert result.mouse_speed_px_s == pytest.approx(400, abs=0.1)
    assert result.mouse_direction_changes == 0


def test_moves_with_the_same_time_do_not_break_the_speed():
    assert features([move(1, 0), move(1, 500)]).mouse_speed_px_s == 0
