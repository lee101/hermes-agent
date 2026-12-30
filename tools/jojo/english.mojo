# English stemming for Jojo's [a-z0-9]+ catalog tokens. Rules adapted
# from Snowball 3.2.1 english.sbl; see SNOWBALL-LICENSE.
@always_inline
def vowel(c: UInt8) -> Bool:
    return c == 97 or c == 101 or c == 105 or c == 111 or c == 117 or c == 121


@always_inline
def ends[s: StaticString](p: Bytes, n: Int) -> Bool:
    comptime size = len(s.as_bytes())
    if n < size:
        return False
    comptime for i in range(size):
        if p[unsafe_offset=n-size+i] != s.as_bytes()[i]:
            return False
    return True


@always_inline
def put[s: StaticString](p: Bytes, start: Int) -> Int:
    comptime for i in range(len(s.as_bytes())):
        p[unsafe_offset=start+i] = s.as_bytes()[i]
    return start + len(s.as_bytes())


def region(p: Bytes, n: Int, start: Int) -> Int:
    for i in range(start+1, n):
        if vowel(p[unsafe_offset=i-1]) and not vowel(p[unsafe_offset=i]):
            return i+1
    return n


def first_region(p: Bytes, n: Int) -> Int:
    comptime prefixes: List[StaticString] = [
        "arsen", "commun", "emerg", "gener", "inter", "later", "organ", "past", "univers"
    ]
    comptime for i in range(len(prefixes)):
        comptime k = len(prefixes[i].as_bytes())
        if n >= k and ends[prefixes[i]](p, k):
            return k
    return region(p, n, 0)


def short_syllable(p: Bytes, n: Int) -> Bool:
    if n < 2:
        return False
    var last = p[unsafe_offset=n-1]
    if n == 2:
        return vowel(p[unsafe_offset=0]) and not vowel(last)
    return ends["past"](p, n) or (
        not vowel(p[unsafe_offset=n-3]) and vowel(p[unsafe_offset=n-2])
        and not vowel(last) and last != 119 and last != 120 and last != 89
    )


def inflections(p: Bytes, length: Int, r1: Int) -> Int:
    var n = length
    if ends["sses"](p, n):
        n -= 2
    elif ends["ied"](p, n) or ends["ies"](p, n):
        n -= 2 if n >= 5 else 1
    elif ends["s"](p, n) and not ends["ss"](p, n) and not ends["us"](p, n):
        for j in range(n-2):
            if vowel(p[unsafe_offset=j]):
                n -= 1
                break

    if ends["eedly"](p, n) or ends["eed"](p, n):
        var base = n - (5 if ends["eedly"](p, n) else 3)
        if base < r1 or (base == 4 and (ends["succ"](p, base) or ends["proc"](p, base))) or (
            base == 3 and ends["exc"](p, base)
        ):
            return n
        return base+2

    var k = n
    if ends["ing"](p, n):
        k -= 3
        if k == 2 and ends["y"](p, k) and not vowel(p[unsafe_offset=0]):
            return put["ie"](p, 1)
        if (k == 3 and (ends["inn"](p, k) or ends["out"](p, k))) or (
            k == 4 and (ends["even"](p, k) or ends["cann"](p, k)
                        or ends["earr"](p, k) or ends["herr"](p, k))
        ):
            return n
    elif ends["ed"](p, n):
        k -= 2
    elif ends["edly"](p, n):
        k -= 4
    elif ends["ingly"](p, n):
        k -= 5
    else:
        return n
    var j = 0
    while j < k and not vowel(p[unsafe_offset=j]):
        j += 1
    if j == k:
        return n
    if ends["at"](p, k) or ends["bl"](p, k) or ends["iz"](p, k):
        return put["e"](p, k)
    comptime doubles: List[StaticString] = ["bb","dd","ff","gg","mm","nn","pp","rr","tt"]
    comptime for i in range(len(doubles)):
        if ends[doubles[i]](p, k):
            var c = p[unsafe_offset=0]
            if k == 3 and (c == 97 or c == 101 or c == 111):
                return k
            return k-1
    if k == r1 and short_syllable(p, k):
        return put["e"](p, k)
    return k


# Match the longest suffix before applying its region constraint. No
# shorter suffix may fire when the longer one fails the region test.
def derive[step: Int](p: Bytes, n: Int, r1: Int, r2: Int) -> Int:
    comptime second: List[List[StaticString]] = [
        ["ization","ize"], ["ational","ate"], ["fulness","ful"], ["ousness","ous"],
        ["iveness","ive"], ["tional","tion"], ["biliti","ble"], ["lessli","less"],
        ["entli","ent"], ["ation","ate"], ["alism","al"], ["aliti","al"],
        ["ousli","ous"], ["iviti","ive"], ["fulli","ful"], ["ogist","og"],
        ["enci","ence"], ["anci","ance"], ["abli","able"], ["izer","ize"],
        ["ator","ate"], ["alli","al"], ["bli","ble"],
    ]
    comptime third: List[List[StaticString]] = [
        ["ational","ate"], ["tional","tion"], ["alize","al"], ["icate","ic"],
        ["iciti","ic"], ["ical","ic"], ["ful",""], ["ness",""],
    ]
    comptime rules = second if step == 2 else third
    comptime for i in range(len(rules)):
        if ends[rules[i][0]](p, n):
            comptime size = len(rules[i][0].as_bytes())
            var k = n-size
            if k >= r1:
                return put[rules[i][1]](p, k)
            return n
    comptime if step == 2:
        if n-3 >= r1 and ends["logi"](p, n):
            return n-1
        if n-2 >= r1 and ends["li"](p, n):
            comptime valid = StaticString("cdeghkmnrt")
            comptime for j in range(len(valid.as_bytes())):
                if p[unsafe_offset=n-3] == valid.as_bytes()[j]:
                    return n-2
    else:
        if n-5 >= r2 and ends["ative"](p, n):
            return n-5
    return n


def strip_region_two(p: Bytes, n: Int, r2: Int) -> Int:
    comptime suffixes: List[StaticString] = [
        "ement","ment","ance","ence","able","ible","ant","ent","ism","ate",
        "iti","ous","ive","ize","al","er","ic","ion"
    ]
    comptime for i in range(len(suffixes)):
        if ends[suffixes[i]](p, n):
            comptime size = len(suffixes[i].as_bytes())
            var k = n-size
            if k >= r2 and (not ends["ion"](p,n) or ends["s"](p,k) or ends["t"](p,k)):
                return k
            return n
    return n


def finish_stem(p: Bytes, length: Int, r1: Int, r2: Int) -> Int:
    var n = strip_region_two(p, length, r2)
    if ends["e"](p,n) and (n > r2 or (n > r1 and not short_syllable(p,n-1))):
        return n-1
    if n > r2 and ends["ll"](p,n):
        return n-1
    return n


@export("jojo_english_v1")
def stem_english(address: Int, length: Int) abi("C") -> Int:
    if address == 0 or length < 1 or length > 1048576:
        return -1
    var p = Bytes(unsafe_from_address=address)
    for i in range(length):
        var c = Int(p[unsafe_offset=i])
        if not lower(c) and not digit(c):
            return -1
    if length < 3:
        return length
    comptime exceptions: List[List[StaticString]] = [
        ["andes","andes"], ["atlas","atlas"], ["bias","bias"], ["cosmos","cosmos"],
        ["howe","howe"], ["news","news"], ["sky","sky"], ["skis","ski"], ["skies","sky"],
        ["idly","idl"], ["gently","gentl"], ["ugly","ugli"], ["early","earli"],
        ["only","onli"], ["singly","singl"],
    ]
    comptime for j in range(len(exceptions)):
        comptime size = len(exceptions[j][0].as_bytes())
        if length == size and ends[exceptions[j][0]](p,length):
            return put[exceptions[j][1]](p,0)
    # Uppercase Y marks a consonant until the final pass.
    for i in range(length):
        if p[unsafe_offset=i] == 121 and (i == 0 or vowel(p[unsafe_offset=i-1])):
            p[unsafe_offset=i] = 89
    var r1 = first_region(p,length)
    var r2 = region(p,length,r1)
    var n = inflections(p,length,r1)
    if n > 2 and (ends["y"](p,n) or ends["Y"](p,n)) and not vowel(p[unsafe_offset=n-2]):
        p[unsafe_offset=n-1] = 105
    n = derive[2](p,n,r1,r2)
    n = derive[3](p,n,r1,r2)
    n = finish_stem(p,n,r1,r2)
    for i in range(n):
        if p[unsafe_offset=i] == 89:
            p[unsafe_offset=i] = 121
    return n
