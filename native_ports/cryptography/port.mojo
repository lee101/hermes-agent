"""Native Mojo PKCS7 padding/unpadding matching cryptography.hazmat.primitives.padding.PKCS7."""


def check_block_size(block_size: Int) raises:
    if block_size < 0 or block_size > 2040 or block_size % 8 != 0:
        raise Error("block_size must be a multiple of 8 in [0, 2040]")


def pkcs7_pad(data: List[UInt8], block_size_bits: Int) raises -> List[UInt8]:
    check_block_size(block_size_bits)
    if block_size_bits == 0:
        raise Error("block_size must be positive")
    var block_bytes = block_size_bits // 8
    var pad_len = block_bytes - (len(data) % block_bytes)
    var out = List[UInt8](capacity=len(data) + pad_len)
    for b in data:
        out.append(b)
    for _ in range(pad_len):
        out.append(UInt8(pad_len))
    return out^


def pkcs7_unpad(data: List[UInt8], block_size_bits: Int) raises -> List[UInt8]:
    check_block_size(block_size_bits)
    if block_size_bits == 0:
        raise Error("block_size must be positive")
    var block_bytes = block_size_bits // 8
    if len(data) == 0 or len(data) % block_bytes != 0:
        raise Error("Invalid padding bytes.")
    var pad_len = Int(data[len(data) - 1])
    if pad_len == 0 or pad_len > block_bytes or pad_len > len(data):
        raise Error("Invalid padding bytes.")
    # Constant-time scan over the padding suffix.
    var bad: UInt8 = 0
    for i in range(len(data) - pad_len, len(data)):
        bad |= data[i] ^ UInt8(pad_len)
    if bad != 0:
        raise Error("Invalid padding bytes.")
    var out = List[UInt8](capacity=len(data) - pad_len)
    for i in range(len(data) - pad_len):
        out.append(data[i])
    return out^
