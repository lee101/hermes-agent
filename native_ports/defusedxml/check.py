"""Compare native defusedxml security scanner against installed defusedxml."""
import subprocess
import sys

from defusedxml import ElementTree as DET
from defusedxml.common import DTDForbidden, EntitiesForbidden, ExternalReferenceForbidden


def classify(xml: str, forbid_dtd: bool, forbid_entities: bool, forbid_external: bool) -> str:
    try:
        DET.fromstring(
            xml,
            forbid_dtd=forbid_dtd,
            forbid_entities=forbid_entities,
            forbid_external=forbid_external,
        )
        return "ok"
    except DTDForbidden:
        return "DTDForbidden"
    except EntitiesForbidden:
        return "EntitiesForbidden"
    except ExternalReferenceForbidden:
        return "ExternalReferenceForbidden"


def main(driver: str) -> None:
    docs = [
        "<root><child>hello</child></root>",
        "<!-- <!DOCTYPE foo> --><root/>",
        "<root><![CDATA[<!DOCTYPE foo [<!ENTITY x 'y'>]>]]></root>",
        "<!DOCTYPE root><root/>",
        "<!DOCTYPE root [<!ENTITY lol 'lol'>]><root/>",
        "<!DOCTYPE root SYSTEM 'http://example.invalid/a.dtd'><root/>",
        "<!DOCTYPE root PUBLIC '-//W3C//DTD X//EN' 'http://example.invalid/a.dtd'><root/>",
        "<!DOCTYPE root [<!ENTITY ext SYSTEM 'file:///etc/passwd'>]><root>&ext;</root>",
        "<!DOCTYPE root [<!ENTITY ext SYSTEM 'file:///etc/passwd'>]><root/>",
        "<root attr='&lt;!DOCTYPE x&gt;'/>",
    ]
    args = []
    expected = []
    for doc in docs:
        for fdtd in (False, True):
            for fent in (False, True):
                for fext in (False, True):
                    # Skip external entity/DTD dereference when forbid_external=False (ElementTree does not fetch external files)
                    if ("SYSTEM" in doc or "PUBLIC" in doc) and not fdtd and not fext:
                        if "<!ENTITY" not in doc or not fent:
                            continue
                    exp = classify(doc, fdtd, fent, fext)
                    args.extend([str(int(fdtd)), str(int(fent)), str(int(fext)), doc])
                    expected.append(exp)
    actual = subprocess.check_output([driver, *args], text=True, timeout=15).splitlines()
    if actual != expected:
        for idx, (a, e) in enumerate(zip(actual, expected)):
            if a != e:
                raise SystemExit(f"defusedxml mismatch at {idx}: got {a} expected {e} for {args[idx*4:idx*4+4]}")
        raise SystemExit("defusedxml count mismatch")
    print(f"defusedxml: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
