import gzip
import os

def compress_file(source_file_path: str, compressed_file_path: str):
    """Compress a file using GZIP format
    Args:
        source_file_path: Path to the file to compress
        compressed_file_path: Path where to save the compressed file
    """
    # Check if output file has correct extension
    if not compressed_file_path.endswith('.gz'):
        raise ValueError('Wrong extension, expected .gz archive')

    # Read input file and compress it
    with open(source_file_path, 'rb') as f_in:
        with gzip.open(compressed_file_path, 'wb') as f_out:
            f_out.writelines(f_in)
