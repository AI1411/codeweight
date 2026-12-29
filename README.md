# codeweight

インストール済みの依存パッケージが使うディスク容量を調べます。まずは Node.js プロジェクトの `node_modules` を対象に、容量の大きなパッケージと複数バージョンが共存するパッケージを探します。

## インストール

Apple Silicon 搭載の macOS 15 以降に対応しています。ビルドには Xcode Command Line Tools が必要です。

```sh
brew install ai1411/tap/codeweight
brew test ai1411/tap/codeweight
```

Homebrew が Python 3.13 を管理し、Blood 0.0.26 はビルド時だけ使用します。

<details>
<summary>ソースから開発する場合</summary>

Blood 0.0.26 と Python 3.13 を用意し、リポジトリ直下で実行します。

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
make check
```

</details>

## 拡張機能

`./codeweight . --save ../before.json` でプロジェクト外に保存し、更新後に `./codeweight . --compare ../before.json` でバイト差を確認します。`--unused` は JS・TS で静的参照を確認できない直接依存を調査候補として表示します。削除は行いません。

## 依存パッケージの内訳を見る

```sh
codeweight .
```

```text
node_modules                   180 MiB
  image-kit                     95 MiB
  build-tools                   48 MiB
  parser-core                   12 MiB
  other packages                25 MiB

Multiple versions
  parser-core@2.1.0              7 MiB  via image-kit
  parser-core@1.8.0              5 MiB  via build-tools
```

この例では `parser-core` の合計 12 MiB を、下段でバージョン別に分けています。バージョンを統一できるかどうかは、依存元の `image-kit` と `build-tools` が要求するバージョンの範囲から判断します。

## 計測対象

表示するのはローカルに展開されたファイルのサイズです。ブラウザに配信される JavaScript のサイズや、パッケージのダウンロード量は別途計測が必要です。

## 開発計画

- [x] パッケージごとにファイルサイズを合算し、入れ子になった依存先の二重集計を防ぐ
- [x] 複数バージョンの依存元をロックファイルからたどる
- [x] 依存関係を更新する前後で容量を比較する
- [x] ソースコードから参照を確認できないパッケージを、削除前の調査候補として示す

## 設計と実装タスク

[要件定義](docs/requirements.md) · [詳細設計](docs/design.md) · [Issue 一覧](https://github.com/AI1411/codeweight/issues)

P0 は初版、P1 は追加機能です。

<a name="tasks"></a>

| 優先度 | 要件 | タスク | 先行要件 |
| --- | --- | --- | --- |
| P0 | [R01](docs/requirements.md#r01) | [#1 インストール済みパッケージの境界を特定する](https://github.com/AI1411/codeweight/issues/1) | なし |
| P0 | [R02](docs/requirements.md#r02) | [#2 二重集計を防いでパッケージ別の容量を表示する](https://github.com/AI1411/codeweight/issues/2) | R01 |
| P0 | [R03](docs/requirements.md#r03) | [#3 複数バージョンの内訳と配置場所を表示する](https://github.com/AI1411/codeweight/issues/3) | R02 |
| P0 | [R04](docs/requirements.md#r04) | [#4 package-lock から導入元と要求範囲を解決する](https://github.com/AI1411/codeweight/issues/4) | R03 |
| P1 | [R05](docs/requirements.md#r05) | [#5 更新前後の容量差を比較する](https://github.com/AI1411/codeweight/issues/5) | R02 |
| P1 | [R06](docs/requirements.md#r06) | [#6 静的参照が見つからない依存先を調査候補として示す](https://github.com/AI1411/codeweight/issues/6) | R01 |
