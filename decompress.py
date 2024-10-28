# Import required decompression modules and utilities
from decompressors import bz2Decompress, gzipDecompress, lzmaDecompress, zipDecompress
import os
import argparse

# Define supported compression types
ZIP_COMPRESSION = "zip"
GZIP_COMPRESSION = "gzip"
BZ2_COMPRESSION = "bz2"
LZMA_COMPRESSION = "lzma"

def get_comp_type(extension: str) -> str:
    """Determine compression type from file extension"""
    # Map file extensions to compression types
    if extension == ".zip":
        return ZIP_COMPRESSION
    if extension == ".gz":
        return GZIP_COMPRESSION
    if extension == ".bz2":
        return BZ2_COMPRESSION
    if extension == ".xz":
        return LZMA_COMPRESSION

    raise ValueError(f'Don\'t know compression type for extension {extension}')

def decompress(compressed_file_path: str, decompressed_file_path: str, compression_type: str):
    """Decompress file using appropriate decompression method"""
    if compression_type == BZ2_COMPRESSION:
        return bz2Decompress.decompress_file(compressed_file_path, decompressed_file_path)
    if compression_type == GZIP_COMPRESSION:
        return gzipDecompress.decompress_file(compressed_file_path, decompressed_file_path)
    if compression_type == LZMA_COMPRESSION:
        return lzmaDecompress.decompress_file(compressed_file_path, decompressed_file_path)
    if compression_type == ZIP_COMPRESSION:
        return zipDecompress.decompress_file(compressed_file_path, decompressed_file_path)

    raise ValueError(f'Don\'t know decompression type for {compression_type} compression type')

def get_compressed_file_info(compressed_file_path: str):
    """Extract filename and extension from compressed file path"""
    compressed_file = os.path.split(compressed_file_path)[1]
    (compressed_file_name, compression_extension) = os.path.splitext(compressed_file)
    return compressed_file_name, compression_extension

def configure_args_parser():
    """Configure and process command line arguments"""
    parser = argparse.ArgumentParser(description='File decompression utility')
    parser.add_argument('--input', required=True,
                        help='Input compressed file path')
    parser.add_argument('--output-dir', required=True,
                        help='Output directory path')

    args = parser.parse_args()

    # Process file and decompress
    compressed_file_name, compression_extension = get_compressed_file_info(args.input)
    compression_type = get_comp_type(compression_extension)
    decompressed_file_path = os.path.join(args.output_dir, compressed_file_name)

    decompress(args.input, decompressed_file_path, compression_type)
    print(f'Decompressed file saved to: {decompressed_file_path}')

if __name__ == '__main__':
    configure_args_parser()
