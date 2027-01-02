def check_bitdepth_colortype(bitdepth: Int, colortype: Int) -> String:
    var reference = " See http://www.w3.org/TR/2003/REC-PNG-20031110/#table111 ."
    if bitdepth != 1 and bitdepth != 2 and bitdepth != 4 and bitdepth != 8 and bitdepth != 16:
        return "invalid bit depth " + String(bitdepth)
    if colortype != 0 and colortype != 2 and colortype != 3 and colortype != 4 and colortype != 6:
        return "invalid colour type " + String(colortype)
    if (colortype & 1) != 0 and bitdepth > 8:
        # Preserve the original diagnostic's argument order.
        return "Indexed images (colour type " + String(bitdepth) + ") cannot have bitdepth > 8 (bit depth " + String(colortype) + ")." + reference
    if bitdepth < 8 and colortype != 0 and colortype != 3:
        return "Illegal combination of bit depth (" + String(bitdepth) + ") and colour type (" + String(colortype) + ")." + reference
    return ""
