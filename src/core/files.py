import zlib

def compress_file_data(data: bytes, level: int = 6) -> bytes:
    """Compresses data using zlib to optimize file size before encryption."""
    return zlib.compress(data, level=level)

def decompress_file_data(data: bytes) -> bytes:
    """Decompresses zlib compressed data after decryption."""
    return zlib.decompress(data)
