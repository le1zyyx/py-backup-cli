from datetime import datetime, timezone
from itertools import compress
import os


def generate_archive_name(filename: str, out_directory: str) -> str:
    # generation and formating of date time now
    utc_time = datetime.now(timezone.utc)
    formatted_date = utc_time.strftime("%Y%m%d")

    # generation N number
    last_n = 0

    # out_directory example C:\\Users\\user_name\\...\\output_dir
    if out_directory:
        dir_elements = os.listdir(out_directory)

        for dir_element in dir_elements:

            # dir_element example:
            # 'photos_gallery_20241026_4.zip'

            if dir_element.startswith(filename):

                # 0                            1
                # ['photos_gallery_20241026_4', 'zip', 'tar']
                dir_el_dot_split = dir_element.split('.')

                # 'photos_gallery_20241026_4'
                dir_el_file_name = dir_el_dot_split[0]

                #  0         1          2           3
                # ['photos', 'gallery', '20241026', '4']
                dir_el_underscore_split = dir_el_file_name.split('_')

                # '20241026'
                dir_el_date = dir_el_underscore_split[-2]

                if dir_el_date != formatted_date:
                    continue

                dir_el_n = dir_el_underscore_split[-1]

                el_n_int = int(dir_el_n)

                if el_n_int > last_n:
                    last_n = el_n_int

    # return generated file name (no extension)
    return f"{filename}_{formatted_date}_{last_n + 1}"


def compress_to_zip(filename: str, out_dir: str) -> None:
    pass


def compress_to_gzip(filename: str, out_dir: str) -> None:
    pass


if __name__ == '__main__':
    print("compress module")

    test_file_name = "photos_gallery"

    out_dir = 'C:\\Users\\Admin\\Desktop\\New folder\\New folder'

    ext = "zip"

    generated_file_name = generate_archive_name(test_file_name, out_dir)

    print(generated_file_name)
    #
    # file_name_with_extension = f'{generated_file_name}.{ext}'
    #
    # print(file_name_with_extension_)