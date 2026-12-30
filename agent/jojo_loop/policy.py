"""Source for py2mojo and reference implementation of the outer turn graph."""

BUDGET = 0
BEGIN = 1
PREPARE = 2
OFFLOAD = 3
ASSEMBLE = 4
PREFLIGHT = 5
ANNOUNCE = 6
REQUEST = 7
RESTART = 8
NORMALIZE = 9
ROUTE = 10
TOOLS = 11
TEXT = 12
RECOVER = 13
FINALIZE = 14
RETURN = 15

NEXT = 0
STOP = 1
REPEAT = 2
RESULT = 3
HAS_TOOLS = 4
ERROR = 5


def advance(phase: int, event: int) -> int:
    if phase == BUDGET:
        return FINALIZE if event == STOP else BEGIN
    if phase == BEGIN:
        return FINALIZE if event == STOP else PREPARE
    if phase == PREPARE:
        return OFFLOAD
    if phase == OFFLOAD:
        return ASSEMBLE
    if phase == ASSEMBLE:
        return PREFLIGHT
    if phase == PREFLIGHT:
        if event == RESULT:
            return RETURN
        if event == STOP:
            return FINALIZE
        return BUDGET if event == REPEAT else ANNOUNCE
    if phase == ANNOUNCE:
        return REQUEST
    if phase == REQUEST:
        return RETURN if event == RESULT else RESTART
    if phase == RESTART:
        if event == STOP:
            return FINALIZE
        return BUDGET if event == REPEAT else NORMALIZE
    if phase == RECOVER:
        return FINALIZE if event == STOP else BUDGET
    if event == ERROR:
        return RECOVER
    if phase == ROUTE:
        return TOOLS if event == HAS_TOOLS else TEXT
    if event == RESULT:
        return RETURN
    if phase == NORMALIZE:
        return BUDGET if event == REPEAT else ROUTE
    if phase == TOOLS or phase == TEXT:
        return FINALIZE if event == STOP else BUDGET
    return FINALIZE
