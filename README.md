# codeweight

インストール済みの依存パッケージが使うディスク容量を調べます。まずは Node.js プロジェクトの `node_modules` を対象に、容量の大きなパッケージと複数バージョンが共存するパッケージを探します。

> **開発状況**　[Blood](https://github.com/anomalyco/blood) で実装予定の CLI です。現在は設計段階で、以下のコマンドと出力は完成時のイメージです。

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

- [ ] パッケージごとにファイルサイズを合算し、入れ子になった依存先の二重集計を防ぐ
- [ ] 複数バージョンの依存元をロックファイルからたどる
- [ ] 依存関係を更新する前後で容量を比較する
- [ ] ソースコードから参照を確認できないパッケージを、削除前の調査候補として示す
