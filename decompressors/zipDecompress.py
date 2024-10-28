import zipfile
import os

def decompress_file(compressed_file_path: str, decompressed_file_path: str):
    """Decompress a ZIP archive
    Args:
        compressed_file_path: Path to the compressed file
        decompressed_file_path: Path where to save the decompressed file
    """
    # Validate file extension
    if not compressed_file_path.endswith('.zip'):
        raise ValueError('Wrong extension, expected .zip archive')

    # Ensure output directory exists
    output_dir = os.path.dirname(decompressed_file_path)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Extract the file
    with zipfile.ZipFile(compressed_file_path, 'r') as zipf:
        # Get the first file in the archive
        first_file = zipf.namelist()[0]
        with zipf.open(first_file) as source:
            with open(decompressed_file_path, 'wb') as target:
                target.write(source.read())
