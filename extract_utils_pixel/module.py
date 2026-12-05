#
# SPDX-FileCopyrightText: 2026 Paranoid Android
# SPDX-License-Identifier: Apache-2.0
#

import os
import re
from os import path

from extract_utils.module import ExtractUtilsModule
from extract_utils.utils import remove_dir_contents

MAX_FILE_SIZE = 100 * 1024 * 1024
SPLIT_PART_SIZE = 95 * 1024 * 1024


def split_file(file_path: str):
    dir_path, name = path.split(file_path)
    part_re = re.compile(rf'{re.escape(name)}\.part\d+')
    for f in os.scandir(dir_path):
        if part_re.fullmatch(f.name):
            os.remove(f.path)

    with open(file_path, 'rb') as f:
        i = 0
        while chunk := f.read(SPLIT_PART_SIZE):
            with open(f'{file_path}.part{i:02}', 'wb') as part:
                part.write(chunk)
            i += 1


class ExtractUtilsPixelModule(ExtractUtilsModule):
    def __init__(self):
        super().__init__(
            device='pixel',
            vendor='google',
            device_rel_path=path.join('vendor', 'google', 'pixel'),
        )

    def cleanup(self):
        for proprietary_file in self.proprietary_files:
            vendor_path = self.proprietary_file_vendor_path(proprietary_file)
            remove_dir_contents(vendor_path)

    def write_makefiles(self, legacy: bool, extract_factory: bool):
        super().write_makefiles(legacy, extract_factory)
        self.split_large_files()

    def split_large_files(self):
        rel_paths = []
        vendor_paths = {
            self.proprietary_file_vendor_path(proprietary_file)
            for proprietary_file in self.proprietary_files
        }
        for vendor_path in vendor_paths:
            for root, _, files in os.walk(vendor_path):
                for name in files:
                    file_path = path.join(root, name)
                    if (
                        path.islink(file_path)
                        or re.search(r'\.part\d+$', name)
                        or path.getsize(file_path) <= MAX_FILE_SIZE
                    ):
                        continue

                    rel_path = path.relpath(file_path, self.vendor_path)
                    print(f'Splitting {rel_path}')
                    split_file(file_path)
                    rel_paths.append(rel_path)

        with open(path.join(self.vendor_path, '.gitignore'), 'w') as f:
            f.writelines(f'/{rel_path}\n' for rel_path in sorted(rel_paths))
