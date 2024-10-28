import tarfile
import os
import random
import string
import argparse


import compress as comp
import decompress as decomp

# List to store file extensions that should be included in backup
ext_list = []

def gen_random_str(size: int):
    """Generate random string for temporary file names"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k = size))

def tar_info_filter(ti: tarfile.TarInfo):
    """Filter function for tar archive creation
    Includes only directories and files with specified extensions"""
    if ti.isdir():
        return ti

    extension = ti.name.split('.')[-1]

    if extension not in ext_list:
        return None

    return ti

def create_tar_file(input_path: str, target_file_path: str):
    """Create tar archive from input directory, filtering by extension"""
    with tarfile.open(target_file_path, 'w') as tar:
        tar.add(input_path, arcname='.', filter=tar_info_filter)

def delete_file(file_path: str):
    """Delete temporary files after processing"""
    os.remove(file_path)

def unpack_tar_file(intput_path: str, output_path: str):
    """Extract contents of tar archive to specified directory"""
    with tarfile.open(intput_path, 'r') as tar:
        tar.extractall(output_path)

def compress(input_path: str, output_path: str, archive_type: str):
    """Main compression function
    1. Creates tar archive with filtered files
    2. Compresses the tar archive
    3. Cleans up temporary files"""
    # Create target file name
    input_file_name, input_file_extension = decomp.get_compressed_file_info(input_path)
    input_file_name = comp.generate_archive_name(input_file_name, output_path)
    comp_type_ext = comp.get_ext(archive_type)

    # Create target tar file with all data
    tar_file_name = f'{input_file_name}{input_file_extension}.tar'
    tar_file_path = os.path.join(output_path, tar_file_name)
    create_tar_file(input_path, tar_file_path)

    # Compress tar file
    target_arch_file_name = f'{tar_file_name}{comp_type_ext}'
    target_file_path = os.path.join(output_path, target_arch_file_name)
    comp.compress(tar_file_path, target_file_path, archive_type)

    # Remove temporary tar file
    delete_file(tar_file_path)

def decompress(input_archive_path: str, output_path: str):
    """Main decompression function
    1. Decompresses the archive
    2. Extracts the tar contents
    3. Cleans up temporary files"""
    # Create temporary file name
    compressed_file_name, compression_extension = decomp.get_compressed_file_info(input_archive_path)
    filename = f'{compressed_file_name}.{gen_random_str(10)}.{compression_extension}'
    target_file_path = os.path.join(output_path, filename)

    # Decompress archive to temporary file
    compression_type = decomp.get_comp_type(compression_extension)
    decomp.decompress(input_archive_path, target_file_path, compression_type)

    # Extract contents and cleanup
    unpack_tar_file(target_file_path, output_path)
    delete_file(target_file_path)

def configure_args_parser():
    """Configure and process command line arguments"""
    parser = argparse.ArgumentParser(description='Backup utility for compressing/decompressing files')

    # Mode (compress/decompress)
    parser.add_argument('-m', '--mode', choices=['compress', 'decompress', 'c', 'd'], required=True,
                        help='Operation mode: compress/c or decompress/d')

    # Input path
    parser.add_argument('--input', required=True,
                        help='Input path (directory for compress, archive file for decompress)')

    # Output directory
    parser.add_argument('--output', required=True,
                        help='Output directory path')

    # Compression type
    parser.add_argument('--type', choices=['zip', 'gzip', 'bz2', 'lzma'],
                        help='Compression type (required for compress mode)')

    # File extensions to include
    parser.add_argument('--extensions', nargs='+', default=['txt'],
                        help='List of file extensions to include (for compress mode)')

    args = parser.parse_args()

    # Convert single-letter modes to full words
    if args.mode == 'c':
        args.mode = 'compress'
    elif args.mode == 'd':
        args.mode = 'decompress'

    ext_list.extend(args.extensions)

    # Process based on mode
    if args.mode == 'compress':
        if not args.type:
            parser.error("--type is required for compress mode")
        compress(args.input, args.output, args.type)
    else:
        decompress(args.input, args.output)

if __name__ == '__main__':
    configure_args_parser()
