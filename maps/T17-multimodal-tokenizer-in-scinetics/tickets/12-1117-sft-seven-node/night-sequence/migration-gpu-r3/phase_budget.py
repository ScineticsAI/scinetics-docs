"""CPU-reviewed candidate only: all phase times derive from one deadline."""
CLEANUP = 30
SAVE_RESERVE = 300
PHASE_MINIMUM = 840  # estimate: loading/updates 540 + save 300; not measured guarantee

def phase_window(phase, now, deadline):
    end = deadline - CLEANUP
    if phase == "nccl":
        if end - now < 2 * PHASE_MINIMUM:
            raise TimeoutError("insufficient complete two-phase window")
        return min(now + 180, end - 2 * PHASE_MINIMUM), None
    if phase == "save106":
        end -= PHASE_MINIMUM
    elif phase != "resume108":
        raise ValueError(phase)
    if end - now < PHASE_MINIMUM:
        raise TimeoutError("insufficient loading/update/save reserve")
    return end, end - SAVE_RESERVE
