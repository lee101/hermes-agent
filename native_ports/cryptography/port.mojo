"""Native Mojo PKCS7 padding/unpadding matching cryptography.hazmat.primitives.padding.PKCS7."""


def check_block_size(block_size: Int) raises:
    if block_size < 0 or block_size > 2040 or block_size % 8 != 0:
        raise Error("block_size must be a multiple of 8 in [0, 2040]")


def pkcs7_pad(data: List[UInt8], block_size_bits: Int) raises -> List[UInt8]:
    check_block_size(block_size_bits)
    if block_size_bits == 0:
        raise Error("block_size must be positive")
    var block_bytes = block_size_bits // 8
    var n = len(data)
    var pad_len = block_bytes - (n % block_bytes)
    var out = List[UInt8](capacity=n + pad_len)
    if n > 0:
        out.extend(Span(data))
    var pad_byte = UInt8(pad_len)
    for _ in range(pad_len):
        out.append(pad_byte)
    return out^


def pkcs7_unpad(data: List[UInt8], block_size_bits: Int) raises -> List[UInt8]:
    check_block_size(block_size_bits)
    if block_size_bits == 0:
        raise Error("block_size must be positive")
    var block_bytes = block_size_bits // 8
    var n = len(data)
    if n == 0 or n % block_bytes != 0:
        raise Error("Invalid padding bytes.")
    var pad_len = Int(data[n - 1])
    if pad_len == 0 or pad_len > block_bytes or pad_len > n:
        raise Error("Invalid padding bytes.")
    # Constant-time scan over the padding suffix.
    var bad: UInt8 = 0
    var pad_byte = UInt8(pad_len)
    for i in range(n - pad_len, n):
        bad |= data[i] ^ pad_byte
    if bad != 0:
        raise Error("Invalid padding bytes.")
    var out_len = n - pad_len
    var out = List[UInt8](capacity=out_len)
    if out_len > 0:
        out.extend(Span(data)[0:out_len])
    return out^
