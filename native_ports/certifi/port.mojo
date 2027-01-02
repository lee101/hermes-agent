"""Native Mojo PEM certificate bundle validator matching certifi.contents()."""
from std.pathlib import Path


comptime BEGIN_CERT = "-----BEGIN CERTIFICATE-----"
comptime END_CERT = "-----END CERTIFICATE-----"


def count_pem_certs(pem_text: String) -> Int:
    """Count well-formed X.509 PEM certificate blocks in a CA bundle."""
    var count = 0
    var in_cert = False
    for raw_line in pem_text.split("\n"):
        var line = String(raw_line).strip()
        if line == BEGIN_CERT:
            in_cert = True
        elif line == END_CERT and in_cert:
            count += 1
            in_cert = False
    return count


def count_pem_certs_file(path: String) raises -> Int:
    """Count PEM certificate blocks in a CA bundle file."""
    if not Path(path).is_file():
        return -1
    var content: String
    with open(path, "r") as f:
        content = f.read()
    return count_pem_certs(content)


def find_system_ca_bundle() -> String:
    """Return the first existing system CA bundle path on Linux/macOS."""
    comptime CANDIDATES = (
        "/etc/ssl/certs/ca-certificates.crt",
        "/etc/pki/tls/certs/ca-bundle.crt",
        "/etc/ssl/ca-bundle.pem",
        "/etc/pki/tls/cacert.pem",
        "/etc/ssl/cert.pem",
    )
    comptime for i in range(len(CANDIDATES)):
        if Path(CANDIDATES[i]).is_file():
            return String(CANDIDATES[i])
    return ""
