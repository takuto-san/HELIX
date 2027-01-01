# HX8のハードウェア

Pythonシミュレーターが担当しているCPUの動きを、少しずつ回路へ置き換えます。現在はALU・R0〜R3・C/Zフラグレジスタを接続しています。命令デコーダー、PC、メモリはまだ接続していません。

## 回路の構成

```text
R0〜R3 -- 読み出しA選択 --> ALUのA入力
       -- 読み出しB選択 --> ALUのB入力

ALU --> Y（生の計算結果）
ALU --> C_next --> Cフラグレジスタ --> 保持されたC
ALU --> Z_next --> Zフラグレジスタ --> 保持されたZ

即値 --------------------> 書き戻し値の選択 --+
ALUのY -----------------> 書き戻し値の選択 --+--> R0〜R3の指定先
```

| ファイル | 担当 |
|---|---|
| `hx8/alu.v` | 足し算、下位8ビット、C_next、Z_nextを作る |
| `hx8/registers.v` | R0〜R3を保存し、2つの値を並行に読み出す |
| `hx8/flags.v` | ADDで使ったC・Zを保持する |
| `hx8/datapath.v` | レジスタ・ALU・フラグを接続し、書き戻し値を選ぶ |

### RISCとの関係

固定長命令・3オペランド・レジスタ間演算はRISCの考え方を取り入れた自作ISAですが、RISC-Vなど既存規格との互換性や規格準拠はありません。C・Zフラグと独自の `PRINT` もあります。また、HX8のR0は常に0になる特別なレジスタではなく、書き換え可能な汎用レジスタです。

## 設計方針

### レジスタの読み書き

2つの読み出し口で、ADDに必要な2つの値を同時に読みます。読み出しはクロックを待たず、選択した現在値を返します。選択には、4本すべてを明示したマルチプレクサーを使います。

書き込みはクロックの立ち上がりだけです。`write_from_alu = 0` なら `immediate`、`1` ならALUのYを指定先へ保存します。保存先と読み出し元が同じ `ADD R0, R0, R1` でも、書き込み前のR0とR1を使って計算してからR0を更新できます。

### C/Zの更新と保持

フラグは独立した2つの1ビットレジスタです。データパスでは、次の式をADDの更新条件に使います。

```text
update_flags = write_enable && write_from_alu
```

| 操作 | 条件 | C・Zの動き |
|---|---|---|
| リセット | `reset = 1` のクロック立ち上がり | 他の条件より優先して `C=0, Z=0` |
| ADD相当 | `write_enable = 1, write_from_alu = 1` | クロック立ち上がりでALUのC_next・Z_nextを保存 |
| SET相当 | `write_enable = 1, write_from_alu = 0` | 前のC・Zを保持 |
| 読み出しだけ | `write_enable = 0` | A/Bの値が変わっても前のC・Zを保持 |
| 書き込み以外の待機 | `update = 0` | クロックが進んでも前のC・Zを保持 |

`result` は生のALU出力なので、選択中の値を変えればその都度変わります。一方、`carry` と `zero` は保存回路の出力なので、次のADDまで残ります。

例えば `ADD R0, R0, R1` が `250 + 10` の場合、R0には `4` が保存され、フラグには `C=1, Z=0` が残ります。rawなALU入力は新しいR0を使った `4 + 10` に変わりますが、保存済みフラグは更新されません。

## テスト内容

### データパス：54チェック

`hx8/tests/datapath_tb.v` で、次を確認します。

1. リセットでR0〜R3とC・Zが0になる
2. 各レジスタへ個別に書き込み、正しく読み出せる
3. 2つの読み出し口が別々のレジスタを同時に選択できる
4. `0+0`、`3+5`、`250+10`、`255+1` の結果・C・Zが正しい
5. ADDのたびにC・Zを上書き更新する
6. `ADD R0, R0, R1` で書き込み前のR0を使って結果を保存できる
7. SET相当の書き込みでC・Zを保持する
8. 読み出し元を変えて生のALU出力が変わってもC・Zを保持する
9. `write_enable = 0` ならレジスタとフラグが変化しない
10. クロックの立ち上がり前には新しい書き込み値が現れない

### フラグ単体：28チェック

`hx8/tests/flags_tb.v` で、次を確認します。

- C・Zの全4パターン `00 / 01 / 10 / 11` を保存できる
- `update = 0` なら入力が反対の値でも、クロック前後とも保持する
- 更新時に前のC・Zをクリアできる
- `reset = 1` は `update = 1` より優先され、両方を0にする
- リセット解除後も `update = 0` なら0を保持する

ALU単体についても、引き続き全65,536通りの入力を確認します。

## 回路シミュレーションを実行

[Icarus Verilog](https://steveicarus.github.io/iverilog/) を使います。リポジトリのルートで実行してください。

### レジスタ・ALU・フラグの接続

```sh
iverilog -g2012 -s hx8_datapath_tb -o /tmp/hx8_datapath_tb \
  hardware/hx8/alu.v hardware/hx8/registers.v hardware/hx8/flags.v \
  hardware/hx8/datapath.v hardware/hx8/tests/datapath_tb.v
vvp /tmp/hx8_datapath_tb
```

```text
PASS: hx8_datapath passed 54 checks
```

### フラグ単体

```sh
iverilog -g2012 -s hx8_flags_tb -o /tmp/hx8_flags_tb \
  hardware/hx8/flags.v hardware/hx8/tests/flags_tb.v
vvp /tmp/hx8_flags_tb
```

```text
PASS: hx8_flags passed 28 checks
```

### ALU単体

```sh
iverilog -g2012 -s hx8_alu_tb -o /tmp/hx8_alu_tb \
  hardware/hx8/alu.v hardware/hx8/tests/alu_tb.v
vvp /tmp/hx8_alu_tb
```

```text
PASS: hx8_alu matches all 65536 input combinations
```

## 現在の検証範囲

- **済**：ALU・レジスタ・C/ZフラグのVerilog記述と回路シミュレーション
- **未**：PC・命令デコーダー・メモリ・入出力
- **未**：FPGA向けのピン割り当て・論理合成・実機への書き込み
- **未**：個別ロジックICを使った配線と、物理ハードウェアでの確認

次はPCと命令デコーダーを追加して、フラグを保持したまま連続した命令を実行できるようにします。
