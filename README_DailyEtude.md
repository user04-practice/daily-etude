# Daily Etude

お題で短文を書く練習アプリです。Etude（エチュード）は「練習曲」という意味で、毎日少しずつ書く練習をするためのアプリです。

- 公開先：https://telcation.f5.si/f/2026-09/260904/Daily-Etude/
- 仕様書：[docs/spec_DailyEtude.md](docs/spec_DailyEtude.md)

## できること

- お題を引いて書く：単語1つか2つ（11ジャンル・840語）から引き、140・500・800・1000字以内で書きます
- デイリーお題：1日1つ、全員に同じお題（単語1つと文字数）が出ます
- 判定：文字数・お題の語・縛り（カタカナ禁止など5種類）を、サーバーのPythonで判定します
- 下書き：入力が止まって3秒後に自動で保存し、どの端末からでも続きを書けます（5つまで）
- シェア：作品を画像（PNG）にして保存したり、URLで渡したりできます（URLはボタンでコピーできます）
- タイマー：書く画面で5〜60分を選び、時間になると画面と音で知らせます
- 整理：作品を1件ずつ削除でき、選んだ作品をテキストファイルに書き出せます
- 記録：書いた日のカレンダー、連続日数、かかった時間の平均を見られます

## 使った技術

| 用途 | 使ったもの |
|---|---|
| 言語 | Python（PCは3.15、本番は3.13） |
| Webの枠組み | Flask |
| ログイン | Flask-Login |
| なりすまし送信（CSRF）の対策 | Flask-WTF |
| データベース | SQLite と Flask-SQLAlchemy |
| 本文の暗号化 | cryptography（Fernet） |
| シェア画像 | Pillow |
| テスト | pytest |
| 公開 | PythonAnywhere |

## フォルダの構成

```
daily-etude/
├─ app.py               起動用のファイル
├─ dailyetude/          アプリ本体
│  ├─ __init__.py       アプリを作る create_app()
│  ├─ views.py          画面と処理（お題・下書き・作品・シェア・記録）
│  ├─ auth.py           登録・ログイン・退会
│  ├─ models.py         テーブルの定義
│  ├─ domain/           Flask を使わない部品（判定・お題・集計・画像など）
│  ├─ templates/        画面（HTML）
│  └─ static/           見た目（CSS）と画面の動き（JavaScript）
├─ data/
│  ├─ words.json        お題の単語
│  ├─ readings.json     お題の語の読み
│  └─ fonts/            シェア画像の書体とライセンス
├─ tests/               テスト
├─ docs/                仕様書
└─ requirements.txt     使うパッケージの一覧
```

## PCで動かす手順

コマンドはどれも、リポジトリのフォルダ（daily-etude）で実行します。

1. 仮想環境を作って有効にしてから、パッケージを入れます

```
python -m pip install -r requirements.txt
```

2. テストを実行し、すべて通ることを確かめます

```
python -m pytest
```

3. アプリを起動し、表示された http://127.0.0.1:5000 をブラウザで開きます

```
python -m flask --app dailyetude run
```

- データベースは、初めて起動したときに instance/dailyetude.sqlite3 に作られます
- PCでは、コードに書いてある開発用の鍵を使います。開発用の鍵はリポジトリで公開されているので、本番では使いません

### 訓練校のPCで動かすとき

訓練校のPCは、pip.exe と、SQLAlchemy のコンパイル済みのファイルがブロックされます。

- pip と pytest は、`python -m pip`・`python -m pytest` の形で実行します
- SQLAlchemy は、環境変数 `DISABLE_SQLALCHEMY_CEXT=1` を設定してから、`--no-binary sqlalchemy` を付けて入れ直します（コンパイル済みのファイルを作らない版になります）

## 本番への反映手順（PythonAnywhere）

1. PCでコミットし、GitHub にプッシュします
2. PythonAnywhere の Bash コンソールで、次の順に実行します

```
workon daily-etude-venv
```

```
cd ~/daily-etude
```

```
git pull
```

3. requirements.txt が変わったときは、パッケージを入れ直してテストを実行します

```
python -m pip install -r requirements.txt
```

```
python -m pytest
```

4. テーブルの列が変わったときは、データベースを作り直します（今ある作品・下書き・アカウントはすべて消えます）

```
rm instance/dailyetude.sqlite3
```

5. Web タブの Reload を押します

### 秘密の値

本番では、次の2つを環境変数で渡します。値は PythonAnywhere の WSGI ファイルにだけ書き、リポジトリやチャットには出しません。

| 環境変数 | 用途 |
|---|---|
| DAILYETUDE_SECRET_KEY | ログインの状態などを守るための鍵 |
| DAILYETUDE_ENCRYPTION_KEY | 本文を暗号化する鍵（なくすと本文が読めなくなるので、控えを安全な場所に残す） |

## ライセンス

### 書体

シェア画像に使う書体は、SIL Open Font License 1.1 で配られているものです。ライセンスの文書は書体と同じフォルダにあります。

| 書体 | ファイル | ライセンスの文書 |
|---|---|---|
| Noto Serif JP（明朝） | data/fonts/NotoSerifJP_Regular.otf | data/fonts/OFL_NotoSerifJP.txt |
| Noto Sans JP（ゴシック） | data/fonts/NotoSansJP_Regular.ttf | data/fonts/OFL_NotoSansJP.txt |
### 使ったパッケージ

Flask、Flask-Login、Flask-WTF、Flask-SQLAlchemy、cryptography、Pillow、pytest は、それぞれのライセンス（BSD・MIT・Apache など）で配られているものを、requirements.txt で入れて使っています。リポジトリにはパッケージ本体を入れていません。
