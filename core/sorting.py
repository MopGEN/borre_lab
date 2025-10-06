from __future__ import annotations

import random
from typing import Any, Dict

from core.state import BubbleState, GameState

StepResult = Dict[str, Any]


def reset_state_bubble(num_items: int = 6) -> BubbleState:
    """
    Crea un BubbleState listo para consumirse por next_step_bubble.
    - items: lista de enteros pseudoaleatoria (longitud = num_items), valores 1..12, sin supuestos de unicidad estricta.
    - i: 0 (se usa como marcador visual de la pasada actual).
    - j: 0 (primer par a comparar).
    - pass_count: 0
    - comparisons, swaps, step_count: 0
    - finished: False
    - pending_swap: None  (permite el patrón compare->swap en dos pasos)
    """
    values = [random.randint(1, 12) for _ in range(max(0, int(num_items)))]
    return BubbleState(
        items=values,
        i=0,
        j=0,
        pass_count=0,
        comparisons=0,
        swaps=0,
        step_count=0,
        finished=False,
        pending_swap=None,
    )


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


def next_step_bubble(state: BubbleState) -> StepResult:
    """Advance the bubble sort visualisation and report the action performed."""
    items = state.items
    total = len(items)

    if total <= 1:
        state.finished = True
        return {"type": "finished", "finished": True, "i": 0, "j": 0}

    if state.finished:
        return {"type": "finished", "finished": True, "i": state.pass_count, "j": 0}

    pass_index = state.pass_count
    limit = total - pass_index - 1
    if limit <= 0:
        state.finished = True
        return {"type": "finished", "finished": True, "i": pass_index, "j": 0}

    # Perform a pending swap from the previous comparison if required.
    if state.pending_swap is not None:
        left, right = state.pending_swap
        state.pending_swap = None
        if 0 <= left < total and 0 <= right < total:
            items[left], items[right] = items[right], items[left]
        state.swaps += 1
        state.step_count += 1
        state.j += 1
        pass_completed = False
        if state.j >= limit:
            state.pass_count += 1
            state.i = state.pass_count
            state.j = 0
            pass_completed = True
            if state.pass_count >= total - 1:
                state.finished = True
        else:
            state.i = pass_index

        return {
            "type": "swap",
            "i": pass_index,
            "j": left,
            "j_next": right,
            "finished": state.finished,
            "pass_completed": pass_completed,
        }

    # Ensure the compare index is within range; advance pass if needed.
    if state.j >= limit:
        state.pass_count += 1
        state.i = state.pass_count
        state.j = 0
        if state.pass_count >= total - 1:
            state.finished = True
            return {"type": "finished", "finished": True, "i": state.pass_count, "j": 0}
        pass_index = state.pass_count
        limit = total - pass_index - 1

    left = state.j
    right = left + 1
    if right >= total:
        state.finished = True
        return {"type": "finished", "finished": True, "i": pass_index, "j": left}

    will_swap = items[left] > items[right]

    state.comparisons += 1
    state.step_count += 1

    pass_completed = False
    if will_swap:
        state.pending_swap = (left, right)
        state.i = pass_index
    else:
        state.j += 1
        if state.j >= limit:
            state.pass_count += 1
            state.i = state.pass_count
            state.j = 0
            pass_completed = True
            if state.pass_count >= total - 1:
                state.finished = True
        else:
            state.i = pass_index

    return {
        "type": "compare",
        "i": pass_index,
        "j": left,
        "j_next": right,
        "finished": state.finished,
        "will_swap": will_swap,
        "pass_completed": pass_completed,
    }


__all__ = ["next_step", "next_step_bubble", "reset_state_bubble", "StepResult"]
