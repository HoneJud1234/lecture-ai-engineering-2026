"""
トレース閲覧ツールのバックエンド

open-quri の記録（traces.jsonl）とインデックス（index.sqlite）を読み、JSON で返す
画面の表示は frontend フォルダが受け持つ。Ctrl + C で終わる
"""

import json
import sqlite3
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, urlsplit

DATA = Path.home() / "dev/02_leaning/aie-exercises-2026-final-assigment/open-quri/apps/demo-api/data"
TRACES = DATA / "traces.jsonl"
INDEX = DATA / "index.sqlite"
PDF_BASE = "http://localhost:8001/static/materials/"

# 自分の PC からだけ開けるアドレス。open-quri の API（8001）とは別のポート番号にする
HOST = "127.0.0.1"
PORT = 8765

FRONTEND = Path(__file__).with_name("frontend")
# ブラウザに渡してよいファイルの一覧。ここに無いパスは 404 にする
STATIC_FILES = {
    "/": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
}


def traces_version() -> str:
    """
    記録の版の取得関数

    traces.jsonl の更新時刻と大きさから、記録が増えたかを見分ける文字列を作る

    Returns:
        更新時刻とバイト数をつないだ文字列。ファイルがまだ無ければ "none"
    """
    try:
        stat = TRACES.stat()
    except FileNotFoundError:
        return "none"
    return f"{stat.st_mtime_ns}-{stat.st_size}"


def load_traces() -> list[dict]:
    """
    トレースの読み込み関数

    traces.jsonl を1行ずつ辞書にする

    Returns:
        古い順のトレースの一覧。ファイルがまだ無ければ空
    """
    try:
        data = TRACES.read_bytes()
    except FileNotFoundError:
        return []
    # 書き込みの途中の行は改行で終わっていないので、最後の改行より後ろは読まない
    complete = data[: data.rfind(b"\n") + 1]
    return [json.loads(line) for line in complete.split(b"\n") if line.strip()]


def load_blocks(block_ids: set[str]) -> dict[str, dict]:
    """
    チャンク本文の読み込み関数

    インデックスを読み取り専用で開き、指定した ID のチャンクの資料名・ページ・PDF のリンク・本文を取り出す

    Args:
        block_ids: 本文が要るチャンクの ID

    Returns:
        チャンクの ID をキーにした辞書。インデックスに無い ID は入らない
    """
    db = sqlite3.connect(f"{INDEX.as_uri()}?mode=ro", uri=True)
    try:
        rows = db.execute(
            "SELECT b.id, m.title, b.page_number, m.file_name, b.content "
            "FROM blocks b JOIN materials m ON m.id = b.material_id "
            "WHERE b.id IN (SELECT value FROM json_each(?))",
            (json.dumps(sorted(block_ids)),),
        ).fetchall()
    finally:
        db.close()
    return {
        block_id: {"title": title, "page": page, "pdf": f"{PDF_BASE}{quote(name)}#page={page}", "text": text}
        for block_id, title, page, name, text in rows
    }


def traces_payload() -> dict:
    """
    画面に渡すデータの作成関数

    全部のトレースと、そこに出てくるチャンクの全文を1つにまとめる

    Returns:
        記録の版（version）・トレース（traces）・チャンク（blocks）の辞書
    """
    # 記録の版の取得関数（traces_version）を呼び出し、本文を読む前の版を受け取る（読む間に増えた質問は次の確認で気づける）
    version = traces_version()
    # トレースの読み込み関数（load_traces）を呼び出し、古い順のトレースの一覧を受け取る
    traces = load_traces()
    returned = {r["block_id"] for t in traces for call in t["tool_calls"] for r in call.get("results") or []}
    cited = {c["block_id"] for t in traces for c in t["citations"]}
    # チャンク本文の読み込み関数（load_blocks）に返ったチャンクと引用の ID を渡し、ID から本文を引ける辞書を受け取る
    return {"version": version, "traces": traces, "blocks": load_blocks(returned | cited)}


class ViewerHandler(BaseHTTPRequestHandler):
    """
    ブラウザからの要求の処理クラス

    画面のファイルと、JSON のデータを返す
    """

    def do_GET(self) -> None:
        """
        GET の要求に答えるメソッド

        パスに合わせて、データ・記録の版・画面のファイルのどれかを返す
        """
        path = urlsplit(self.path).path
        try:
            # 全部のトレースの場合
            if path == "/api/traces":
                # 画面に渡すデータの作成関数（traces_payload）を呼び出し、最新の記録の辞書を受け取る
                self.reply(200, "application/json", json.dumps(traces_payload(), ensure_ascii=False).encode())
            # 記録が増えたかの確認の場合
            elif path == "/api/version":
                # 記録の版の取得関数（traces_version）を呼び出し、いまの版の文字列を受け取る
                self.reply(200, "application/json", json.dumps({"version": traces_version()}).encode())
            # 画面のファイルの場合
            elif path in STATIC_FILES:
                name, content_type = STATIC_FILES[path]
                self.reply(200, content_type, (FRONTEND / name).read_bytes())
            # それ以外の場合
            else:
                self.reply(404, "text/plain", b"not found")
        except (OSError, sqlite3.Error, ValueError, KeyError) as error:
            print(f"{path} を返せなかった: {error!r}", flush=True)
            self.reply(500, "text/plain", repr(error).encode())

    def reply(self, status: int, content_type: str, body: bytes) -> None:
        """
        応答を送るメソッド

        ブラウザに古い内容を使わせない指定を付けて、本文を送る

        Args:
            status: HTTP のステータスコード。例: 200
            content_type: 本文の種類。例: "text/html"
            body: 本文
        """
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        """
        アクセス記録を出さないためのメソッド

        2秒おきの確認でターミナルが埋まるのを防ぐ
        """


class ViewerServer(ThreadingHTTPServer):
    """
    二重に起動できない閲覧サーバーのクラス

    Windows では既定のままだと同じポート番号で2つ起動できてしまうので、番号の使い回しを止める
    """

    allow_reuse_address = False


def main() -> None:
    """
    閲覧サーバーを起動してブラウザで開く処理

    Ctrl + C が押されるまで動き続ける
    """
    url = f"http://{HOST}:{PORT}/"
    try:
        server = ViewerServer((HOST, PORT), ViewerHandler)
    except OSError as error:
        print(f"起動できませんでした（{error}）")
        print(f"すでに起動していれば、{url} をブラウザで開いてください")
        raise SystemExit(1) from None
    print(f"{url} で表示中。質問を送ると自動で更新される。終わるときは Ctrl + C", flush=True)
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("終了した")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
