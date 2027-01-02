from std.sys import argv
from port import split_cmd


def main():
    var args = argv()
    for i in range(1, len(args)):
        try:
            var words = split_cmd(args[i])
            print(len(words))
            for j in range(len(words)):
                print(len(words[j].as_bytes()))
                print(words[j])
        except e:
            print("ERROR", e)
