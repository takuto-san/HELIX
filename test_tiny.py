import contextlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tiny import Computer, compile_source


class TinyTest(unittest.TestCase):
    def test_nested_addition_and_wrap(self):
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(out):
            Computer(compile_source('let x = 250\nprint x + (3 + 5)'), Path(tmp) / 'disk').run()
        self.assertEqual(out.getvalue(), '2\n')

    def test_persistence_across_processes(self):
        base = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as tmp:
            disk = Path(tmp) / 'disk'
            def run(source):
                return subprocess.run([sys.executable, str(base / 'tiny.py'), str(base / source), '--disk', str(disk)], text=True, capture_output=True, check=True)
            self.assertEqual(run('demo.tiny').stdout, '230\n')
            self.assertEqual(disk.read_bytes(), bytes([230]))
            self.assertEqual(run('read.tiny').stdout, '230\n')

    def test_bad_programs_and_missing_disk(self):
        for source in ('print missing', 'print 256', 'print 1 - 2', 'oops', 'print 1\n' * 65):
            with self.subTest(source=source), self.assertRaises(ValueError):
                compile_source(source)
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(FileNotFoundError):
            Computer(compile_source('load'), Path(tmp) / 'missing').run()

    def test_trace_exposes_execution(self):
        err = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            Computer(compile_source('print 2 + 3'), Path(tmp) / 'disk', True).run()
        self.assertIn('命令=ADD', err.getvalue())
        self.assertIn('命令=HALT', err.getvalue())

if __name__ == '__main__':
    unittest.main()
