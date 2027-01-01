#!/usr/bin/env python3
"""A tiny compiler and computer. All hardware here is simulated."""
import argparse
import ast
from pathlib import Path
import sys

# All instructions are two bytes: opcode, operand. Data lives at 128..255.
HALT, LDI, LOAD, STORE, ADD, OUT, SAVE, READ = range(8)
NAMES = ('HALT', 'LDI', 'LOAD', 'STORE', 'ADD', 'OUT', 'SAVE', 'READ')


def compile_source(source):
    code, variables = [], {}
    next_temp = [255]

    def emit(op, value=0):
        code.extend((op, value))

    def expression(node):
        if isinstance(node, ast.Constant) and type(node.value) is int and 0 <= node.value <= 255:
            emit(LDI, node.value)
        elif isinstance(node, ast.Name) and node.id in variables:
            emit(LOAD, variables[node.id])
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            expression(node.left)
            slot = next_temp[0]
            if slot < 128 + len(variables):
                raise ValueError('メモリ不足')
            next_temp[0] -= 1
            emit(STORE, slot)
            expression(node.right)
            emit(ADD, slot)
            next_temp[0] += 1
        else:
            raise ValueError('式は 0〜255 の整数、定義済み変数、足し算のみ使えます')

    for number, line in enumerate(source.splitlines(), 1):
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        try:
            if line.startswith('let '):
                name, sep, expr = line[4:].partition('=')
                name = name.strip()
                if not sep or not name.isidentifier():
                    raise ValueError('let 名前 = 式 の形式で書いてください')
                expression(ast.parse(expr.strip(), mode='eval').body)
                if name not in variables:
                    if 128 + len(variables) > next_temp[0]:
                        raise ValueError('メモリ不足')
                    variables[name] = 128 + len(variables)
                emit(STORE, variables[name])
            elif line.startswith('print '):
                expression(ast.parse(line[6:].strip(), mode='eval').body)
                emit(OUT)
            elif line.startswith('save '):
                expression(ast.parse(line[5:].strip(), mode='eval').body)
                emit(SAVE)
            elif line == 'load':
                emit(READ)
                emit(OUT)
            else:
                raise ValueError('使える文は let、print、save、load です')
        except (ValueError, SyntaxError) as exc:
            raise ValueError('{}行目: {}'.format(number, exc)) from exc
    emit(HALT)
    if len(code) > 128:
        raise ValueError('プログラムが長すぎます（命令領域は128バイト）')
    return bytes(code)


class Computer:
    def __init__(self, code, disk, trace=False):
        if len(code) > 128 or len(code) % 2:
            raise ValueError('不正なプログラムサイズ')
        self.memory = bytearray(256)
        self.memory[:len(code)] = code
        self.length, self.pc, self.acc = len(code), 0, 0
        self.disk, self.trace = Path(disk), trace

    def run(self):
        while self.pc < self.length:
            pc = self.pc
            op, arg = self.memory[pc:pc + 2]
            self.pc += 2
            if op >= len(NAMES):
                raise ValueError('未知の命令: {}'.format(op))
            if self.trace:
                print('PC={:03} 命令={} {} ACC={}'.format(pc, NAMES[op], arg, self.acc), file=sys.stderr)
            if op == HALT:
                return
            if op == LDI:
                self.acc = arg
            elif op == LOAD:
                self.acc = self.memory[arg]
            elif op == STORE:
                self.memory[arg] = self.acc
            elif op == ADD:
                self.acc = (self.acc + self.memory[arg]) % 256
            elif op == OUT:
                print(self.acc)
            elif op == SAVE:
                self.disk.write_bytes(bytes([self.acc]))
            elif op == READ:
                data = self.disk.read_bytes()
                if len(data) != 1:
                    raise ValueError('ストレージには1バイト必要です')
                self.acc = data[0]
        raise ValueError('HALT がありません')


def main():
    parser = argparse.ArgumentParser(description='学習用の仮想コンピューター')
    parser.add_argument('source', type=Path, help='自作言語のファイル')
    parser.add_argument('--disk', type=Path, default=Path('tiny.disk'), help='仮想ストレージのファイル')
    parser.add_argument('--trace', action='store_true', help='実行する命令を表示')
    args = parser.parse_args()
    try:
        code = compile_source(args.source.read_text(encoding='utf-8'))
        Computer(code, args.disk, args.trace).run()
    except (OSError, ValueError) as exc:
        print('エラー: {}'.format(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
