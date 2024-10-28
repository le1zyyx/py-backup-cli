import lzma

def compress_file(source_file_path: str, out_file_path: str) -> None:
    if not out_file_path.endswith('.xz'):
        raise ValueError('Wrong extension, expected .xz')

    with open(source_file_path, 'rb') as f_in:
        with lzma.open(out_file_path, 'wb') as f_out:
            f_out.write(f_in.read())
