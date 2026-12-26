import pytest

from bond_agent.events import KeyClass, KeyStroke, MouseAction, MouseEvent, WindowSwitch
from bond_agent.replay import ReplayError, read_events

KEY = '{"type": "key", "pressed_at": 1, "released_at": 1.1, "key_class": "correction"}'
MOVE = '{"type": "mouse", "at": 2, "action": "move", "x": 10, "y": 20}'


def test_reads_events_in_order_and_skips_empty_lines():
    assert list(read_events([KEY, "", "\n", MOVE])) == [
        KeyStroke(1.0, 1.1, KeyClass.CORRECTION),
        MouseEvent(2.0, MouseAction.MOVE, 10.0, 20.0),
    ]


def test_same_file_gives_the_same_events():
    assert list(read_events([KEY, MOVE])) == list(read_events([KEY, MOVE]))


@pytest.mark.parametrize(
    "line",
    [
        "secret-123",
        '["secret-123"]',
        '"secret-123"',
        '{"pressed_at": 1}',
        '{"type": "secret-123"}',
        '{"type": "key", "pressed_at": 1, "released_at": 2, "key_class": "secret-123"}',
        KEY.replace("}", ', "char": "secret-123"}'),
        KEY.replace("1.1", "0.5"),
        MOVE.replace("10", "null"),
    ],
)
def test_bad_line_is_reported_by_number_only(line):
    with pytest.raises(ReplayError) as error:
        list(read_events([MOVE, line]))
    assert str(error.value) == "line 2 is not a valid event"
    assert error.value.__cause__ is None


def test_reads_a_window_switch():
    assert list(read_events(['{"type": "switch", "at": 1.5}'])) == [WindowSwitch(1.5)]
    with pytest.raises(ReplayError):
        list(read_events(['{"type": "switch", "at": 1.5, "title": "x"}']))
