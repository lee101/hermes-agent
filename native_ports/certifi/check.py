"""Compare native certifi PEM bundle counter against installed certifi."""
import subprocess
import sys

import certifi


def main(driver: str) -> None:
    bundle_path = certifi.where()
    contents = certifi.contents()
    expected_count = contents.count("-----BEGIN CERTIFICATE-----")
    actual_file = int(subprocess.check_output([driver, "--file", bundle_path], text=True, timeout=10).strip())
    if actual_file != expected_count or actual_file < 50:
        raise SystemExit(f"certifi file count mismatch: {actual_file} != {expected_count}")
    samples = [
        "",
        "-----BEGIN CERTIFICATE-----\nAAAA\n-----END CERTIFICATE-----\n",
        "-----BEGIN CERTIFICATE-----\nAAAA\n",
        "-----END CERTIFICATE-----\n",
        "x\n-----BEGIN CERTIFICATE-----\nA\n-----END CERTIFICATE-----\n-----BEGIN CERTIFICATE-----\nB\n-----END CERTIFICATE-----\n",
        "-----BEGIN CERTIFICATE-----\r\nA\r\n-----END CERTIFICATE-----\r\n",
    ]
    expected = [0, 1, 0, 0, 2, 1]
    out = [int(x) for x in subprocess.check_output([driver, *samples], text=True, timeout=10).splitlines()]
    if out != expected:
        raise SystemExit(f"certifi sample mismatch: {out} != {expected}")
    print(f"certifi: {len(samples) + 1} matches ({expected_count} certs in bundle)")


if __name__ == "__main__":
    main(sys.argv[1])
