import bz2

def decompress_file(compressed_file_path: str, decompressed_file_path: str):
    if not compressed_file_path.endswith('.bz2'):
        raise ValueError('Wrong extension, expected .bz2 archive')

    with bz2.open(compressed_file_path, 'rb') as f_in:
        with open(decompressed_file_path, 'wb') as f_out:
            f_out.write(f_in.read())