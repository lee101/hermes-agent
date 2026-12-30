# Generated from policy.py by generate.py; do not edit.

def u_advance(u_phase: Int, u_event: Int) -> Int:
    if ((u_phase == 0)):
        return (14 if ((u_event == 1)) else 1)
    if ((u_phase == 1)):
        return (14 if ((u_event == 1)) else 2)
    if ((u_phase == 2)):
        return 3
    if ((u_phase == 3)):
        return 4
    if ((u_phase == 4)):
        return 5
    if ((u_phase == 5)):
        if ((u_event == 3)):
            return 15
        if ((u_event == 1)):
            return 14
        return (0 if ((u_event == 2)) else 6)
    if ((u_phase == 6)):
        return 7
    if ((u_phase == 7)):
        return (15 if ((u_event == 3)) else 8)
    if ((u_phase == 8)):
        if ((u_event == 1)):
            return 14
        return (0 if ((u_event == 2)) else 9)
    if ((u_phase == 13)):
        return (14 if ((u_event == 1)) else 0)
    if ((u_event == 5)):
        return 13
    if ((u_phase == 10)):
        return (11 if ((u_event == 4)) else 12)
    if ((u_event == 3)):
        return 15
    if ((u_phase == 9)):
        return (0 if ((u_event == 2)) else 10)
    if (((u_phase == 11)) or ((u_phase == 12))):
        return (14 if ((u_event == 1)) else 0)
    return 14

@export("mojosub_advance")
def mojosub_wrap_u_advance(u_phase: Int, u_event: Int) abi("C") -> Int:
    return u_advance(u_phase, u_event)
