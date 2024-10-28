import bz2

def compress_file(source_file_path: str, out_file_path: str) -> None:
    if not out_file_path.endswith('.bz2'):
        raise ValueError('Wrong extension, expected .bz2')

    with open(source_file_path, 'rb') as f_in:
        with bz2.open(out_file_path, 'wb') as f_out:
            f_out.write(f_in.read())

