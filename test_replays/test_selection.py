from types import SimpleNamespace

import pytest

from sc2reader.data import Unit
from sc2reader.engine import GameEngine
from sc2reader.engine.plugins import SelectionTracker
from sc2reader.events.game import create_control_group_event
from sc2reader.factories.plugins.replay import (
    SelectionTracker as ReplaySelectionTracker,
)


@pytest.fixture(params=[4, 5], ids=["steal-and-set", "steal-and-add"])
def stolen_group(request):
    player = SimpleNamespace()
    units = [Unit(1), Unit(2)]
    selected = SimpleNamespace(
        name="SelectionEvent",
        player=player,
        frame=1,
        control_group=10,
        mask_type="None",
        mask_data=[],
        objects=units,
        new_units=units,
    )

    def control(frame, group, kind):
        event = create_control_group_event(
            frame,
            1,
            {
                "control_group_index": group,
                "control_group_update": kind,
                "remove_mask": ("None", []),
            },
        )
        event.player = player
        return event

    # Stealing all units from group 1 emits a separate delete in the same frame.
    player.events = [
        selected,
        control(1, 1, 0),
        control(2, 2, request.param),
        control(2, 1, 3),
    ]
    replay = SimpleNamespace(
        entities=[player], events=player.events, opt={"debug": False}
    )

    return replay, player, units


def test_delete_control_group(stolen_group):
    replay, player, units = stolen_group
    GameEngine([SelectionTracker()]).run(replay)
    assert not replay.plugin_failures
    assert player.selection[1] == []
    assert player.selection[2] == player.selection[10] == units


def test_delete_control_group_history(stolen_group):
    replay, player, units = stolen_group
    ReplaySelectionTracker()(replay)
    assert player.selection[1][1].objects == units
    assert player.selection[2][1].objects == []
    assert player.selection[2][2].objects == player.selection[2][10].objects == units
