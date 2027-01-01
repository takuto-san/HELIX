import contextlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from helix8 import Helix8, assemble


BASE = Path(__file__).resolve().parent


def execute(source, trace=False):
    stdout = io.StringIO()
    stderr = io.StringIO()
    cpu = Helix8(assemble(source), trace=trace)
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        cpu.run()
    return stdout.getvalue(), stderr.getvalue(), cpu


class Helix8Test(unittest.TestCase):
    def test_assembler_produces_four_byte_instructions(self):
        source = '''\
SET R0, 250
SET R1, 10
ADD R2, R0, R1
PRINT R2
HALT
'''
        self.assertEqual(assemble(source), bytes((
            1, 0, 250, 0,
            1, 1, 10, 0,
            2, 2, 0, 1,
            3, 2, 0, 0,
            0, 0, 0, 0,
        )))

    def test_add_updates_result_carry_and_zero(self):
        cases = (
            (0, 0, 0, 0, 1),
            (3, 5, 8, 0, 0),
            (250, 10, 4, 1, 0),
            (255, 1, 0, 1, 1),
        )
        for left, right, expected, carry, zero in cases:
            with self.subTest(left=left, right=right):
                output, _, cpu = execute(
                    'SET R0, {}\nSET R1, {}\nADD R2, R0, R1\nPRINT R2\nHALT\n'.format(
                        left, right
                    )
                )
                self.assertEqual(output, '{}\n'.format(expected))
                self.assertEqual(cpu.registers[2], expected)
                self.assertEqual(cpu.carry, carry)
                self.assertEqual(cpu.zero, zero)

    def test_each_add_replaces_both_flags(self):
        _, _, cpu = execute('''\
SET R0, 255
SET R1, 1
ADD R2, R0, R1
SET R0, 3
SET R1, 5
ADD R2, R0, R1
HALT
''')
        self.assertEqual(cpu.registers[2], 8)
        self.assertEqual(cpu.carry, 0)
        self.assertEqual(cpu.zero, 0)

    def test_add_reads_sources_before_overwriting_destination(self):
        _, _, cpu = execute('''\
SET R0, 250
SET R1, 10
ADD R0, R0, R1
HALT
''')
        self.assertEqual(cpu.registers[0], 4)
        self.assertEqual(cpu.carry, 1)
        self.assertEqual(cpu.zero, 0)

    def test_jump_taken_and_not_taken(self):
        program = '''\
SET R0, {right}
SET R1, 0
ADD R2, R0, R1
JZ 24
SET R3, 99
PRINT R3
PRINT R2
HALT
'''
        taken, _, taken_cpu = execute(program.format(right=0))
        self.assertEqual(taken, '0\n')
        self.assertEqual(taken_cpu.registers[3], 0)
        self.assertEqual(taken_cpu.zero, 1)
        not_taken, _, not_taken_cpu = execute(program.format(right=1))
        self.assertEqual(not_taken, '99\n1\n')
        self.assertEqual(not_taken_cpu.registers[3], 99)
        self.assertEqual(not_taken_cpu.zero, 0)

    def test_trace_shows_state_before_each_instruction(self):
        output, trace, cpu = execute('''\
SET R0, 255
SET R1, 1
ADD R2, R0, R1
PRINT R2
HALT
''', trace=True)
        lines = trace.splitlines()
        self.assertEqual(output, '0\n')
        self.assertEqual(len(lines), 5)
        self.assertIn('PC=000 命令=SET', lines[0])
        self.assertIn('PC=008 命令=ADD', lines[2])
        self.assertTrue(lines[2].endswith('C=0 Z=0'))
        self.assertTrue(lines[3].endswith('C=1 Z=1'))
        self.assertEqual(cpu.pc, 20)

    def test_maximum_instruction_capacity(self):
        code = assemble('SET R0, 0\n' * 31 + 'HALT\n')
        self.assertEqual(len(code), 128)
        cpu = Helix8(code)
        cpu.run()
        self.assertEqual(cpu.pc, 128)

    def test_bad_assembly_is_rejected(self):
        cases = (
            '',
            '# comment only\n',
            ',,,\n',
            'NOPE R0\n',
            'SET R4, 1\n',
            'SET R0, 256\n',
            'SET R0, -1\n',
            'SET R0\n',
            'JZ 2\nHALT\n',
            'JZ 8\nHALT\n',
            'HALT\n' * 33,
        )
        for source in cases:
            with self.subTest(source=source), self.assertRaises(ValueError):
                assemble(source)

    def test_bad_machine_code_and_missing_halt_are_rejected(self):
        for code in (b'\xff\x00\x00\x00', b'\x01\x04\x01\x00'):
            with self.subTest(code=code), self.assertRaises(ValueError):
                Helix8(code).run()
        with self.assertRaisesRegex(ValueError, 'HALT'):
            Helix8(assemble('SET R0, 1\n')).run()
        for code in (b'', b'\x00\x00', b'\x00' * 132):
            with self.subTest(size=len(code)), self.assertRaises(ValueError):
                Helix8(code)

    def test_command_line_samples(self):
        for name, expected in (('add.h8', '4\n'), ('jump.h8', '0\n')):
            with self.subTest(name=name):
                result = subprocess.run(
                    [sys.executable, str(BASE / 'helix8.py'), str(BASE / 'examples' / name)],
                    text=True,
                    capture_output=True,
                    check=True,
                )
                self.assertEqual(result.stdout, expected)
        traced = subprocess.run(
            [sys.executable, str(BASE / 'helix8.py'), str(BASE / 'examples' / 'add.h8'), '--trace'],
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertIn('命令=ADD', traced.stderr)
        self.assertIn('命令=HALT', traced.stderr)

    def test_command_line_reports_error_without_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'bad.h8'
            source.write_text('SET R4, 1\n', encoding='utf-8')
            result = subprocess.run(
                [sys.executable, str(BASE / 'helix8.py'), str(source)],
                text=True,
                capture_output=True,
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn('1行目', result.stderr)
        self.assertNotIn('Traceback', result.stderr)


if __name__ == '__main__':
    unittest.main()
