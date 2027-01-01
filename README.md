# HELIX

HELIXは、**CPU・メモリ・ストレージ・OS・自作言語を自分で作って学ぶプロジェクト**です。最初は8ビットCPUから始め、将来は32ビットCPUと実機を目指します。

現在はPythonでHX8を動かせます。実機はまだありません。

## HELIXシリーズ

| 名前 | 役割 | 状態 |
|---|---|---|
| **HELIX** | プロジェクト全体 | 開発中 |
| **HX8** | 8ビットCPU | Pythonで5命令、ALU・R0〜R3・C/ZをVerilogで検証済み |
| **HX32** | 将来の32ビットCPU | 未設計 |
| **HELIX One** | 最初の実機 | 未製作 |
| **helixOS** | 小さな自作OS | 未実装 |
| **HELIX Studio** | 自作言語の開発環境 | 未実装 |

**Tiny** はHX8とは別仕様の参考モデルです。[Tinyの説明はこちら](docs/tiny.md)。

## HX8クイックスタート

`SET`、`ADD`、`PRINT`、`HALT`、`JZ` を、Python上のCPUシミュレーターで実行できます。

### 1. セットアップ

GitとPython 3.9以降を用意してください。追加パッケージは不要です。

```sh
git --version
python3 --version

git clone https://github.com/takuto-san/HELIX.git
cd HELIX
```

### 2. サンプルを実行

ターミナルで次を実行します。`#` の右側は、それぞれの表示結果です。

```sh
python3 hx8.py examples/add.hx8
# 4

python3 hx8.py examples/jump.hx8
# 0
```

- `add.hx8`：`250 + 10 = 260` を8ビットで折り返し、`4` になります
- `jump.hx8`：Z=1で `JZ 24` が働き、`99` の表示を飛ばします

### 3. CPUの状態を見る

`--trace` を付けると、各命令の実行前のPC、レジスタ、C、Zを表示します。

```sh
python3 hx8.py examples/add.hx8 --trace
```

### 4. テストを実行

HX8だけ：

```sh
python3 -m unittest -v test_hx8
```

Tinyも含めて全部：

```sh
python3 -m unittest -v
```

最後に `OK` と表示されれば成功です。

## ハードウェア

ALU・R0〜R3・C/ZフラグレジスタをVerilogで接続済みです。ALU全65,536通り、フラグ28チェック、接続54チェックを確認済みです。FPGA・実機は未実施です。

[ハードウェアの手順と検証範囲](hardware/README.md)

## ディレクトリ構成

```text
HELIX/
├── README.md           # 概要と実行手順
├── docs/
│   ├── hx8.md          # HX8の設計
│   └── tiny.md         # Tinyの説明
├── examples/
│   ├── add.hx8         # 8ビットの折り返しを試す
│   └── jump.hx8        # JZを試す
├── hardware/
│   ├── README.md       # 回路の手順と検証範囲
│   └── hx8/
│       ├── alu.v       # ALUとC_next・Z_next
│       ├── registers.v # R0〜R3の保存と読み書き
│       ├── flags.v     # C/Zの更新と保持
│       ├── datapath.v  # レジスタ・ALU・フラグの接続
│       └── tests/
│           ├── alu_tb.v # ALUの全組み合わせテスト
│           ├── flags_tb.v # フラグ28チェック
│           └── datapath_tb.v # 接続54チェック
├── hx8.py              # アセンブラーとシミュレーター
├── test_hx8.py         # HX8のテスト
├── tiny.py             # Tinyのコンパイラーと仮想コンピューター
├── demo.tiny           # Tinyの計算・保存サンプル
├── read.tiny           # Tinyの読み出しサンプル
├── test_tiny.py        # Tinyのテスト
└── .gitignore          # 生成物の除外設定
```

詳細：[HX8設計](docs/hx8.md) / [Tinyの説明](docs/tiny.md)

## 次の予定

1. PC・命令デコーダーを追加して連続した命令を実行する
2. `LOAD`・`STORE` と入出力回路を実装し、実機でプログラムを動かす
3. HX32、helixOS、HELIX Studioを設計する

[HX8の詳しい設計はこちら](docs/hx8.md)
