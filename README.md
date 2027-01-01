# HELIX

HELIXは、**CPU・メモリ・ストレージ・OS・自作言語を自分で作って学ぶプロジェクト**です。最初は8ビットCPUから始め、将来は32ビットCPUと実機を目指します。

現在はPythonでHELIX-8を動かせます。実機はまだありません。

## HELIXシリーズ

| 名前 | 役割 | 状態 |
|---|---|---|
| **HELIX** | プロジェクト全体 | 開発中 |
| **HELIX-8** | 8ビットCPU | Pythonで5命令を実行可能 |
| **HELIX-32** | 将来の32ビットCPU | 未設計 |
| **HELIX One** | 最初の実機 | 未製作 |
| **helixOS** | 小さな自作OS | 未実装 |
| **HELIX Studio** | 自作言語の開発環境 | 未実装 |

**Tiny** はHELIX-8とは別仕様の参考モデルです。[Tinyの説明はこちら](docs/tiny.md)。

## HELIX-8クイックスタート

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
python3 helix8.py examples/add.h8
# 4

python3 helix8.py examples/jump.h8
# 0
```

- `add.h8`：`250 + 10 = 260` を8ビットで折り返し、`4` になります
- `jump.h8`：Z=1で `JZ 24` が働き、`99` の表示を飛ばします

### 3. CPUの状態を見る

`--trace` を付けると、各命令の実行前のPC、レジスタ、C、Zを表示します。

```sh
python3 helix8.py examples/add.h8 --trace
```

### 4. テストを実行

HELIX-8だけ：

```sh
python3 -m unittest -v test_helix8
```

Tinyも含めて全部：

```sh
python3 -m unittest -v
```

最後に `OK` と表示されれば成功です。

## ディレクトリ構成

```text
HELIX/
├── README.md              # 概要と実行手順
├── docs/
│   ├── helix-8.md         # HELIX-8の設計
│   └── tiny.md            # Tinyの説明
├── examples/
│   ├── add.h8             # 8ビットの折り返しを試す
│   └── jump.h8            # JZを試す
├── helix8.py              # アセンブラーとシミュレーター
├── test_helix8.py         # HELIX-8のテスト
├── tiny.py                # Tinyのコンパイラーと仮想コンピューター
├── demo.tiny              # Tinyの計算・保存サンプル
├── read.tiny              # Tinyの読み出しサンプル
├── test_tiny.py           # Tinyのテスト
└── .gitignore             # 生成物の除外設定
```

詳細：[HELIX-8設計](docs/helix-8.md) / [Tinyの説明](docs/tiny.md)

## 次の予定

1. `LOAD`・`STORE` を追加してメモリを読み書きする
2. CPUを実機の回路で動かす
3. HELIX-32、helixOS、HELIX Studioを設計する

[HELIX-8の詳しい設計はこちら](docs/helix-8.md)
