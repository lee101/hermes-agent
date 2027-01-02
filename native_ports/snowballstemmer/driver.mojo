from std.sys import argv
from port import BaseStemmer


def main() raises:
    var args = argv()
    if len(args) != 5:
        raise Error("expected CURRENT CURSOR LIMIT GROUP")
    var stemmer = BaseStemmer(args[1], Int(args[2]), Int(args[3]))
    var matched = stemmer.in_grouping(args[4])
    print(1 if matched else 0, stemmer.cursor)
