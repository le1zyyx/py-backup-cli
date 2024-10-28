import gzip
import os

def decompress_file(compressed_file_path: str, decompressed_file_path: str):
    """Decompress a GZIP archive
    Args:
        compressed_file_path: Path to the compressed file
        decompressed_file_path: Path where to save the decompressed file
    """
    # Validate file extension
    if not compressed_file_path.endswith('.gz'):
        raise ValueError('Wrong extension, expected .gz archive')

    # Ensure output directory exists
    output_dir = os.path.dirname(decompressed_file_path)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Decompress the file
    with gzip.open(compressed_file_path, 'rb') as f_in:
        with open(decompressed_file_path, 'wb') as f_out:
            f_out.write(f_in.read())
