from core.sorting import reset_state_bubble, next_step_bubble

def run_once(n):
    st = reset_state_bubble(n)
    while getattr(st, "finished", False) is not True:
        _ = next_step_bubble(st)
    assert st.items == sorted(st.items), "La lista final no quedó ordenada"
    assert st.step_count == st.comparisons + st.swaps, "step_count != comparisons+swaps"
    return st

for n in (6, 8):
    st = run_once(n)
    print(f"OK ({n}):", st.items)
    print("comparisons =", st.comparisons, "swaps =", st.swaps, "steps =", st.step_count)
