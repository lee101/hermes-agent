def expand_interval(gt: String, ge: String, lt: String, le: String) raises -> List[String]:
    var bounds = List[String]()
    if gt != "_":
        bounds.append("Gt:" + String(Int(gt)))
    if ge != "_":
        bounds.append("Ge:" + String(Int(ge)))
    if lt != "_":
        bounds.append("Lt:" + String(Int(lt)))
    if le != "_":
        bounds.append("Le:" + String(Int(le)))
    return bounds^
