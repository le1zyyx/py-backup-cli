from fileinput import filename

import compress as comp
import decompress as decomp


if __name__ == '__main__':
    print('backup')
    filename1 = "файл_один"
    result = comp.generate_archive_name(filename1)
    print(result)
