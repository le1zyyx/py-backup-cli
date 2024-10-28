import lzma

def decompress_file(compressed_file_path: str, decompressed_file_path: str):
    if not compressed_file_path.endswith('.xz'):
        raise ValueError('Wrong extension, expected .xz archive')

    with lzma.open(compressed_file_path, 'rb') as f_in:
        with open(decompressed_file_path, 'wb') as f_out:
            f_out.write(f_in.read())