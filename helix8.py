#!/usr/bin/env python3
"""HELIX-8 assembler and reference simulator. Hardware is simulated."""
import argparse
from pathlib import Path
import sys

INSTRUCTION_SIZE = 4
CODE_SIZE = 128
MEMORY_SIZE = 256
REGISTERS = ('R0', 'R1', 'R2', 'R3')
OPCODES = {
    'HALT': 0,
    'SET': 1,
    'ADD': 2,
    'PRINT': 3,
    'JZ': 6,
}
NAMES = {code: name for name, code in OPCODES.items()}


def parse_register(token):
    """Return a register index from assembly text such as R0."""
    if token not in REGISTERS:
        raise ValueError('レジスタは R0、R1、R2、R3 のいずれかを指定してください')
    return REGISTERS.index(token)


def parse_byte(token, label='値'):
    """Parse an unsigned decimal byte."""
    try:
        value = int(token, 10)
    except ValueError as exc:
        raise ValueError('{}は0〜255の整数で指定してください'.format(label)) from exc
    if not 0 <= value <= 255:
        raise ValueError('{}は0〜255の整数で指定してください'.format(label))
    return value


def require_operands(mnemonic, tokens, total):
    if len(tokens) != total:
        examples = {
            'SET': 'SET R0, 3',
            'ADD': 'ADD R2, R0, R1',
            'PRINT': 'PRINT R2',
            'HALT': 'HALT',
            'JZ': 'JZ 24',
        }
        raise ValueError('{} の形式が違います（例: {}）'.format(mnemonic, examples[mnemonic]))


def assemble(source):
    """Translate HELIX-8 assembly text into four-byte instructions."""
    code = []
    jumps = []

    for line_number, raw_line in enumerate(source.splitlines(), 1):
        line = raw_line.split('#', 1)[0].strip()
        if not line:
            continue
        tokens = line.replace(',', ' ').upper().split()
        if not tokens:
            raise ValueError('{}行目: 命令を指定してください'.format(line_number))
        mnemonic = tokens[0]
        try:
            if mnemonic not in OPCODES:
                raise ValueError('使える命令は HALT、SET、ADD、PRINT、JZ です')
            require_operands(mnemonic, tokens, {
                'SET': 3,
                'ADD': 4,
                'PRINT': 2,
                'HALT': 1,
                'JZ': 2,
            }[mnemonic])
            opcode = OPCODES[mnemonic]
            if mnemonic == 'SET':
                code.extend((opcode, parse_register(tokens[1]), parse_byte(tokens[2]), 0))
            elif mnemonic == 'ADD':
                code.extend((
                    opcode,
                    parse_register(tokens[1]),
                    parse_register(tokens[2]),
                    parse_register(tokens[3]),
                ))
            elif mnemonic == 'PRINT':
                code.extend((opcode, parse_register(tokens[1]), 0, 0))
            elif mnemonic == 'JZ':
                address = parse_byte(tokens[1], 'ジャンプ先アドレス')
                jumps.append((line_number, address))
                code.extend((opcode, address, 0, 0))
            else:
                code.extend((opcode, 0, 0, 0))
        except ValueError as exc:
            raise ValueError('{}行目: {}'.format(line_number, exc)) from exc

    if not code:
        raise ValueError('命令がありません')
    if len(code) > CODE_SIZE:
        raise ValueError('プログラムが長すぎます（命令領域は128バイト、最大32命令です）')
    for line_number, address in jumps:
        if address % INSTRUCTION_SIZE or address >= len(code):
            raise ValueError(
                '{}行目: ジャンプ先はプログラム内の4バイト命令の先頭アドレスを指定してください'.format(line_number)
            )
    return bytes(code)


def check_register(index):
    if not 0 <= index < len(REGISTERS):
        raise ValueError('不正なレジスタ番号です: R{}'.format(index))


class Helix8:
    """A small HELIX-8 computer with simulated memory and registers."""

    def __init__(self, code, trace=False):
        if not code or len(code) % INSTRUCTION_SIZE or len(code) > CODE_SIZE:
            raise ValueError('プログラムは1〜32個の4バイト命令で指定してください')
        self.memory = bytearray(MEMORY_SIZE)
        self.memory[:len(code)] = code
        self.code_length = len(code)
        self.registers = [0, 0, 0, 0]
        self.pc = 0
        self.carry = 0
        self.zero = 0
        self.trace = trace

    def fetch(self):
        if self.pc % INSTRUCTION_SIZE or self.pc + INSTRUCTION_SIZE > self.code_length:
            raise ValueError(
                '次の命令アドレスが不正です（PC={}）。HALTとジャンプ先を確認してください'.format(self.pc)
            )
        return self.memory[self.pc:self.pc + INSTRUCTION_SIZE]

    def show_trace(self, pc, opcode, a, b, c):
        print(
            'PC={:03} 命令={} {} {} {}  R0={} R1={} R2={} R3={} C={} Z={}'.format(
                pc, NAMES[opcode], a, b, c, *self.registers, self.carry, self.zero
            ),
            file=sys.stderr,
        )

    def run(self):
        """Execute instructions until HALT; raise ValueError for invalid execution."""
        while True:
            pc = self.pc
            opcode, a, b, c = self.fetch()
            if opcode not in NAMES:
                raise ValueError('未知のオペコードです: {}'.format(opcode))
            self.pc += INSTRUCTION_SIZE
            if self.trace:
                self.show_trace(pc, opcode, a, b, c)

            if opcode == OPCODES['HALT']:
                return
            if opcode == OPCODES['SET']:
                check_register(a)
                self.registers[a] = b
            elif opcode == OPCODES['ADD']:
                check_register(a)
                check_register(b)
                check_register(c)
                total = self.registers[b] + self.registers[c]
                result = total % 256
                self.registers[a] = result
                self.carry = int(total >= 256)
                self.zero = int(result == 0)
            elif opcode == OPCODES['PRINT']:
                check_register(a)
                print(self.registers[a])
            elif opcode == OPCODES['JZ'] and self.zero:
                self.pc = a


def main():
    parser = argparse.ArgumentParser(description='HELIX-8のアセンブラーとシミュレーター')
    parser.add_argument('source', type=Path, help='HELIX-8アセンブリーのファイル')
    parser.add_argument('--trace', action='store_true', help='各命令の実行前の状態を表示')
    args = parser.parse_args()
    try:
        source = args.source.read_text(encoding='utf-8')
        Helix8(assemble(source), trace=args.trace).run()
    except (OSError, ValueError) as exc:
        print('エラー: {}'.format(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
