# Import required compression modules and utilities
from compressors import gzipCompress, zipCompress, bz2Compress, lzmaCompress
import os
import argparse
from datetime import datetime, timezone

# Define supported compression types
ZIP_COMPRESSION = "zip"
GZIP_COMPRESSION = "gzip"
BZ2_COMPRESSION = "bz2"
LZMA_COMPRESSION = "lzma"

def generate_archive_name(filename: str, out_directory: str) -> str:
    """Generate unique archive name with timestamp and sequence number
    Format: filename_YYYYMMDD_N"""
    # Get current UTC time
    utc_time = datetime.now(timezone.utc)
    formatted_date = utc_time.strftime("%Y%m%d")

    # Find highest sequence number for today
    last_n = 0
    if out_directory:
        dir_elements = os.listdir(out_directory)
        for dir_element in dir_elements:
            if dir_element.startswith(filename):
                dir_el_dot_split = dir_element.split('.')
                dir_el_file_name = dir_el_dot_split[0]
                dir_el_underscore_split = dir_el_file_name.split('_')
                dir_el_date = dir_el_underscore_split[-2]

                if dir_el_date != formatted_date:
                    continue

                dir_el_n = dir_el_underscore_split[-1]
                el_n_int = int(dir_el_n)
                if el_n_int > last_n:
                    last_n = el_n_int

    return f"{filename}_{formatted_date}_{last_n + 1}"

def compress(source_file_path: str, destination_file_path: str, compression_type: str):
    """Compress file using specified compression method"""
    if compression_type == ZIP_COMPRESSION:
        return zipCompress.compress_file(source_file_path, destination_file_path)

    if compression_type == GZIP_COMPRESSION:
        return gzipCompress.compress_file(source_file_path, destination_file_path)

    if compression_type == BZ2_COMPRESSION:
        return bz2Compress.compress_file(source_file_path, destination_file_path)

    if compression_type == LZMA_COMPRESSION:
        return lzmaCompress.compress_file(source_file_path, destination_file_path)

    raise ValueError(f'Unknown compression type {compression_type}')

def get_ext(compression_type: str) -> str:
    """Get file extension for specified compression type"""
    if compression_type == ZIP_COMPRESSION:
        return ".zip"
    if compression_type == GZIP_COMPRESSION:
        return ".gz"
    if compression_type == BZ2_COMPRESSION:
        return ".bz2"
    if compression_type == LZMA_COMPRESSION:
        return ".xz"

    raise ValueError(f'Unknown compression type {compression_type}')

def configure_args_parser():
    """Configure and process command line arguments"""
    parser = argparse.ArgumentParser(description='File compression utility')
    parser.add_argument('--input', required=True,
                        help='Input file path')
    parser.add_argument('--output-dir', required=True,
                        help='Output directory path')
    parser.add_argument('--type', choices=['zip', 'gzip', 'bz2', 'lzma'], required=True,
                        help='Compression type')

    args = parser.parse_args()

    # Generate output filename and compress
    directory, file = os.path.split(args.input)
    file_name, file_ext = os.path.splitext(file)
    destination_file_name = generate_archive_name(file_name, args.output_dir)
    comp_type_ext = get_ext(args.type)
    destination_file = f'{destination_file_name}{file_ext}{comp_type_ext}'
    destination_file_path = os.path.join(args.output_dir, destination_file)

    compress(args.input, destination_file_path, args.type)
    print(f'Compressed file saved to: {destination_file_path}')

if __name__ == '__main__':
    configure_args_parser()
