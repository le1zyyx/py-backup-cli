import zipfile
import os

def compress_file(source_file_path: str, compressed_file_path: str):
    """Compress a file using ZIP format
    Args:
        source_file_path: Path to the file to compress
        compressed_file_path: Path where to save the compressed file
    """
    # Check if output file has correct extension
    if not compressed_file_path.endswith('.zip'):
        raise ValueError('Wrong extension, expected .zip archive')

    # Get the base filename without path
    base_name = os.path.basename(source_file_path)

    # Create ZIP archive and add the file
    with zipfile.ZipFile(compressed_file_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(source_file_path, base_name)
