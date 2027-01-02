"""Compare native PKCS7 padding/unpadding against installed cryptography."""
import subprocess
import sys

from cryptography.hazmat.primitives import padding


def main(driver: str) -> None:
    cases = []
    for bits in (64, 128, 256):
        for payload in (b"", b"a", b"hello world", b"x" * 15, b"x" * 16, b"x" * 17, bytes(range(33))):
            cases.append(("pad", bits, payload))
            p = padding.PKCS7(bits).padder()
            padded = p.update(payload) + p.finalize()
            cases.append(("unpad", bits, padded))
            # Corrupt last byte
            bad = padded[:-1] + bytes([(padded[-1] ^ 1) or 2])
            cases.append(("unpad", bits, bad))
        cases.append(("unpad", bits, b""))
        cases.append(("unpad", bits, b"\x00" * (bits // 8)))
    args = []
    expected = []
    for mode, bits, data in cases:
        args.extend([mode, str(bits), data.hex()])
        try:
            ctx = padding.PKCS7(bits).padder() if mode == "pad" else padding.PKCS7(bits).unpadder()
            out = ctx.update(data) + ctx.finalize()
            expected.append("OK:" + out.hex())
        except ValueError:
            expected.append("ERR")
    actual = subprocess.check_output([driver, *args], text=True, timeout=15).splitlines()
    if actual != expected:
        for idx, (a, e) in enumerate(zip(actual, expected)):
            if a != e:
                raise SystemExit(f"cryptography mismatch at {idx}: {a} != {e}")
        raise SystemExit("cryptography count mismatch")
    print(f"cryptography: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
