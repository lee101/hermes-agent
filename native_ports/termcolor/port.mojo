def colored(text: String, color: String) raises -> String:
    """Apply a named foreground with force_color=True."""
    comptime palette = (
        ("black", "30"), ("grey", "30"), ("red", "31"), ("green", "32"),
        ("yellow", "33"), ("blue", "34"), ("magenta", "35"), ("cyan", "36"),
        ("light_grey", "37"), ("dark_grey", "90"), ("light_red", "91"),
        ("light_green", "92"), ("light_yellow", "93"), ("light_blue", "94"),
        ("light_magenta", "95"), ("light_cyan", "96"), ("white", "97"),
    )
    comptime for i in range(len(palette)):
        if color == palette[i][0]:
            return String("\x1b[", palette[i][1], "m", text, "\x1b[0m")
    raise Error("unknown foreground color")
