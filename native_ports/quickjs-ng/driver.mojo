from std.sys import argv
from port import eval_int_expr


def main():
    var args = argv()
    for i in range(1, len(args)):
        try:
            print("OK:" + String(eval_int_expr(args[i])))
        except:
            print("ERR")
