def SeparateFlagArgs(args: List[String]) -> Tuple[List[String], List[String]]:
    var split = len(args)
    for i in range(len(args)):
        if args[i] == "--":
            split = i
    var fire_args = List[String]()
    var flag_args = List[String]()
    for i in range(split):
        fire_args.append(args[i].copy())
    for i in range(split + 1, len(args)):
        flag_args.append(args[i].copy())
    return (fire_args^, flag_args^)
