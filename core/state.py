from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import List, Optional, Tuple


MODES = ("idle", "selecting", "swapping", "finished")


@dataclass
class GameState:
    items: List[int] = field(default_factory=list)
    i: int = -1
    j: int = -1
    min_index: int = -1
    comparisons: int = 0
    swaps: int = 0
    step_count: int = 0
    mode: str = "idle"
    font_scale: bool = False
    high_contrast: bool = False

    def __post_init__(self) -> None:
        if self.mode not in MODES:
            raise ValueError(f"Modo desconocido: {self.mode!r}. Debe ser uno de {MODES}.")


@dataclass
class BubbleState:
    items: List[int] = field(default_factory=list)
    i: int = 0
    j: int = 0
    pass_count: int = 0
    comparisons: int = 0
    swaps: int = 0
    step_count: int = 0
    finished: bool = False
    pending_swap: Optional[Tuple[int, int]] = None
    font_scale: bool = False
    high_contrast: bool = False


def _random_items(num_items: int) -> List[int]:
    if num_items < 1:
        raise ValueError("num_items debe ser al menos 1")
    pool_size = max(num_items * 2, 10)
    base_pool = list(range(1, pool_size + 1))
    return random.sample(base_pool, num_items)


def reset_state(
    num_items: int = 6,
    *,
    font_scale: bool = False,
    high_contrast: bool = False,
) -> GameState:
    """Create a fresh game state with shuffled unique items and cleared counters."""
    return GameState(
        items=_random_items(num_items),
        font_scale=font_scale,
        high_contrast=high_contrast,
    )


def reset_state_bubble(
    num_items: int = 6,
    *,
    font_scale: bool = False,
    high_contrast: bool = False,
) -> BubbleState:
    """Return a fresh bubble sort state with counters reset."""
    return BubbleState(
        items=_random_items(num_items),
        font_scale=font_scale,
        high_contrast=high_contrast,
    )


__all__ = ["GameState", "BubbleState", "reset_state", "reset_state_bubble", "MODES"]
