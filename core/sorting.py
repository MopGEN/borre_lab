from __future__ import annotations

from typing import Any, Dict

from core.state import GameState

StepResult = Dict[str, Any]


def next_step(state: GameState) -> StepResult:
    """Advance the selection sort by one step, tracking only compare/swap actions."""
    items = state.items
    total = len(items)
    step_type = None

    if total <= 1:
        state.mode = "finished"
        state.i = 0 if total else -1
        state.j = -1
        state.min_index = state.i
        return {"type": "finished", "finished": True}

    if state.mode == "finished" or state.i >= total - 1:
        state.mode = "finished"
        state.i = total - 1
        state.j = -1
        state.min_index = total - 1
        return {"type": "finished", "finished": True}

    if state.mode == "idle" or state.i < 0 or state.j < 0 or state.min_index < 0:
        state.i = 0
        state.j = 1 if total > 1 else -1
        state.min_index = 0
        state.mode = "selecting"
        return {
            "type": "setup",
            "i": state.i,
            "j": state.j,
            "min_index": state.min_index,
            "finished": False,
        }

    if state.min_index < state.i or state.min_index >= total:
        state.min_index = state.i
    if state.j <= state.i:
        state.j = state.i + 1
    if state.j > total:
        state.j = total

    if state.j < total:
        compare_index = state.j
        step_type = "compare"
        state.mode = "selecting"

        if items[compare_index] < items[state.min_index]:
            state.min_index = compare_index

        state.j += 1
        result: StepResult = {
            "type": step_type,
            "i": state.i,
            "j": compare_index,
            "min_index": state.min_index,
            "finished": False,
        }
    else:
        from_idx = state.i
        to_idx = state.min_index
        if to_idx != from_idx:
            step_type = "swap"
            items[from_idx], items[to_idx] = items[to_idx], items[from_idx]
        else:
            step_type = "advance"

        state.i += 1
        if state.i >= total - 1:
            state.mode = "finished"
            state.j = -1
            state.min_index = state.i
            finished_flag = True
        else:
            state.mode = "selecting"
            state.min_index = state.i
            state.j = state.i + 1
            finished_flag = False

        result = {
            "type": step_type,
            "i": from_idx,
            "j": state.j,
            "min_index": to_idx,
            "finished": finished_flag,
        }

    if step_type == "compare":
        state.comparisons += 1
    elif step_type == "swap":
        state.swaps += 1

    if step_type in ("compare", "swap"):
        state.step_count += 1

    return result


__all__ = ["next_step", "StepResult"]
