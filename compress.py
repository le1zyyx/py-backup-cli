from datetime import datetime, timezone
from itertools import compress


def generate_archive_name(filename: str) -> str:
    utc_time = datetime.now(timezone.utc)
    formatted_time = utc_time.strftime("%Y%m%d")
    date_file = f"{filename}_{formatted_time}_N.tar.xz"
    return date_file

def compress_to_zip(filename: str, out_dir: str) -> None:
    pass

def compress_to_gzip(filename: str, out_dir: str) -> None:
    pass

if __name__ == '__main__':
    print(compress)

