def signal_repr(owner: String, frozen: Bool, listeners: List[Int]) -> String:
    var result = String("<Signal owner=") + owner.copy() + ", frozen="
    if frozen:
        result += "True"
    else:
        result += "False"
    result += ", ["
    for i in range(len(listeners)):
        if i > 0:
            result += ", "
        result += String(listeners[i])
    result += "]>"
    return result^
