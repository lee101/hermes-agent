def getmodebands(mode: String) raises -> Int:
    if mode == "1" or mode == "L" or mode == "P" or mode == "I" or mode == "F":
        return 1
    if mode == "I;16" or mode == "I;16L" or mode == "I;16B" or mode == "I;16N":
        return 1
    if mode == "LA" or mode == "La" or mode == "PA":
        return 2
    if mode == "RGB" or mode == "YCbCr" or mode == "LAB" or mode == "HSV":
        return 3
    if mode == "RGBA" or mode == "RGBa" or mode == "RGBX" or mode == "CMYK":
        return 4
    raise Error("KeyError")
