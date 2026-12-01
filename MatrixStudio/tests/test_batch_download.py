import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from image_batches import write_batch_archive


class BatchDownloadTest(unittest.TestCase):
    def test_archive_preserves_order_and_bytes_and_skips_unavailable_files(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            first, second, missing = (char * 32 + '.png' for char in 'abc')
            (output / first).write_bytes(b'first image')
            (output / second).write_bytes(b'second image')
            items = [
                {'index': 2, 'name': 'Cruz', 'image': '/outputs/' + second},
                {'index': 1, 'name': 'Dragón / Tierra', 'image': '/outputs/' + first},
                {'index': 3, 'name': 'Missing', 'image': '/outputs/' + missing},
                {'index': 4, 'name': 'Invalid', 'image': '/outputs/../' + first},
            ]
            target = io.BytesIO()
            write_batch_archive(target, output, items)
            with zipfile.ZipFile(target) as archive:
                self.assertEqual(archive.namelist(), ['0001_Dragon-Tierra.png', '0002_Cruz.png'])
                self.assertEqual(archive.read('0001_Dragon-Tierra.png'), b'first image')
                self.assertEqual(archive.read('0002_Cruz.png'), b'second image')

    def test_empty_archive_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, 'No hay imágenes'):
                write_batch_archive(io.BytesIO(), Path(directory), [])
