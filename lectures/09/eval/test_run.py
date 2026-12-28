"""
run.py のテスト

偽の open-quri を手元で動かし、料金をかけずに送信・条件の検査・集計を確かめる
"""

import csv
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # noqa: E402

SCOPE = {"type": "lecture", "course_slug": "c", "lecture_slug": "l"}
CASES = [
    {"id": "1", "turns": ["質問1"], "scope": None, "reference": {"expected": "正解1"}},
    {"id": "2", "turns": ["失敗する質問"], "scope": None, "reference": {"expected": "正解2"}},
    {"id": "3", "turns": ["一つ目", "二つ目"], "scope": None, "reference": {"expected": "正解3"}},
    {"id": "4", "turns": ["講義の質問"], "scope": SCOPE, "reference": {"expected": "正解4"}},
]
MAIN_PY = "SqliteKeywordRetriever(_index_conn{k}),\nSqliteVectorRetriever(_index_conn, embedder{k}),\n"


def to_jsonl(rows: list[dict]) -> str:
    """
    JSONL への変換関数

    辞書のリストを、1 行に 1 件の文字列にする
    """
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)


def make_trace(sequence_id: str, question: str, thread_id: str = "t", prompt: str = "plain0", hits: int = 5,
               model: str = "luna", elapsed_s: float = 10.0, input_tokens: int = 1000) -> dict:
    """
    偽のトレースの作成関数

    open-quri の traces.jsonl と同じ形の 1 件を作る
    """
    return {
        "sequence_id": sequence_id, "thread_id": thread_id, "question": question, "answer": f"{question}の回答",
        "versions": {"model": model, "system_prompt_sha256": prompt, "index": {"modified_at": "day1"}},
        "tool_calls": [{"results": [{}] * hits}], "elapsed_s": elapsed_s,
        "usage": {"input_tokens": input_tokens, "output_tokens": 100},
    }


class FakeQuri:
    """
    偽の open-quri

    /v1/chat に答え、本物と同じようにトレースを書く
    """

    def __init__(self, trace_file: Path):
        self.trace_file, self.bodies, self.changed_files = trace_file, [], []
        self.hits, self.prompt, self.model, self.always_fail = 3, "plain0", "luna", False
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                fake.bodies.append(body)
                self.send_response(200)
                self.end_headers()
                for event in fake.answer(body, len(fake.bodies)):
                    self.wfile.write(f"data: {json.dumps(event, ensure_ascii=False)}\n\n".encode())
                self.wfile.write(b"data: [DONE]\n\n")

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def answer(self, body: dict, n: int) -> list[dict]:
        """
        偽の応答の作成メソッド

        質問に応じて、回答かエラーのイベントを作る
        """
        thread_id = body.get("thread_id") or f"thread-{n}"
        events = [{"type": "start"}, {"type": "data-thread", "data": {"threadId": thread_id}}]
        if self.always_fail or body["message"] == "失敗する質問":
            return [*events, {"type": "error", "errorCode": "internal_error", "errorText": "NG"}, {"type": "finish"}]
        prompt = "scoped0" if "scope" in body else self.prompt
        trace = make_trace(f"new-{n}", body["message"], thread_id, prompt, self.hits, self.model, 6.0, 600)
        with self.trace_file.open("a", encoding="utf-8") as f:
            f.write(to_jsonl([trace]))
        return [*events, {"type": "source-document", "title": "資料", "pageNumber": 2},
                {"type": "data-sequence", "data": {"sequenceId": f"new-{n}"}}, {"type": "finish"}]


@pytest.fixture
def quri(tmp_path, monkeypatch):
    """
    テスト用の環境の準備

    偽の open-quri のフォルダ・変更前の記録・質問を一時フォルダに作る
    """
    root = tmp_path / "open-quri"
    trace_file = root / "apps/demo-api/data/traces.jsonl"
    trace_file.parent.mkdir(parents=True)
    (root / run.TOP_K_FILE).parent.mkdir()
    trace_file.write_text(to_jsonl([
        make_trace("o1", "質問1"), make_trace("o3a", "一つ目", "t3"), make_trace("o3b", "二つ目", "t3"),
        make_trace("o4", "講義の質問", "t4", "scoped0"),
    ]), encoding="utf-8")
    (tmp_path / "cases.jsonl").write_text(to_jsonl(CASES), encoding="utf-8")
    (tmp_path / "records.json").write_text(json.dumps({"1": ["o1"], "2": [], "3": ["o3a", "o3b"], "4": ["o4"]}), encoding="utf-8")
    fake = FakeQuri(trace_file)
    fake.runs = tmp_path / "runs"

    def set_top_k(value: int | None) -> None:
        text = MAIN_PY.format(k=f", top_k={value}" if value else "")
        (root / run.TOP_K_FILE).write_text(text, encoding="utf-8")
        fake.changed_files = [run.TOP_K_FILE] if value else []

    monkeypatch.setattr(run, "CASES", tmp_path / "cases.jsonl")
    monkeypatch.setattr(run, "BEFORE_RECORDS", tmp_path / "records.json")
    monkeypatch.setattr(run, "RUNS_DIR", fake.runs)
    monkeypatch.setattr(run, "git", lambda _, *args: "abc123\n" if args[0] == "rev-parse" else "\n".join(fake.changed_files))
    url = f"http://127.0.0.1:{fake.server.server_port}"
    fake.set_top_k = set_top_k
    fake.run = lambda *args: run.main(["--open-quri", str(root), "--api-url", url, *args])
    set_top_k(None)
    yield fake
    fake.server.shutdown()
    fake.server.server_close()


def test_前後を比べる一連の流れ(quri, capsys):
    assert quri.run("import") == 0
    quri.set_top_k(3)
    assert quri.run("send", "--name", "topk3", "--change", "topk") == 0
    # 2 つ目の発言だけが、1 つ目と同じスレッドに送られる
    assert [b.get("thread_id") for b in quri.bodies] == [None, None, None, "thread-3", None]
    # 講義の指定は、そのページから送る質問だけに付く
    assert ["scope" in b for b in quri.bodies] == [False, False, False, False, True]
    with (quri.runs / "topk3/sheet.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert [r["#"] for r in rows] == ["1", "2", "3", "4"]
    assert "回答なし" in rows[1]["回答"] and "【2回目】\n二つ目の回答" in rows[2]["回答"]
    assert rows[0]["引用元"] == "資料 p.2" and all(r["判定"] == "" for r in rows)
    capsys.readouterr()
    assert quri.run("summary", "--after", "topk3") == 0
    out = capsys.readouterr().out
    # 前後とも失敗した #2 を除く 3 問（発言は 4 回）で比べる
    assert "3 問の合計" in out and "[注意]" not in out
    assert "| 秒数 | 40.0 | 24.0 | -40.0% |" in out and "| 入力トークン | 4,000 | 2,400 | -40.0% |" in out


def test_片方だけ回答が返らない質問は合計に入れない():
    def ok(case_id: str) -> list[dict]:
        return [{"case_id": case_id, "round": 1, "status": "ok", "trace": make_trace("x", "q")}]

    failed = [{"case_id": "2", "round": 1, "status": "error", "trace": None}]
    text = run.build_summary(CASES[:2], {"1": ok("1"), "2": failed}, {"1": ok("1"), "2": ok("2")}, ("前", "後"))
    assert "1 問の合計" in text and "| 秒数 | 10.0 | 10.0 | +0.0% |" in text
    assert "- 前: 1 問（#2）" in text and "- 後: 0 問" in text


def test_変えていないのに変更後として送ると送る前に止まる(quri):
    quri.run("import")
    assert quri.run("send", "--name", "topk3", "--change", "topk") == 1
    assert quri.bodies == []


def test_変更を残したまま変更前として送ると送る前に止まる(quri):
    quri.run("import")
    quri.set_top_k(3)
    assert quri.run("send", "--name", "before", "--only", "1") == 1
    assert quri.bodies == []


@pytest.mark.parametrize(("field", "value"), [("prompt", "other"), ("model", "other"), ("hits", 5)])
def test_動いた条件が予定と違うと1問目で止まり保存しない(quri, field, value):
    quri.run("import")
    quri.set_top_k(3)
    setattr(quri, field, value)
    assert quri.run("send", "--name", "topk3", "--change", "topk") == 1
    assert len(quri.bodies) == 1 and not (quri.runs / "topk3/results.jsonl").exists()


@pytest.mark.parametrize(("model", "code"), [("cheap", 0), ("luna", 1)])
def test_モデルの変更はモデルが変わったときだけ通る(quri, model, code):
    quri.run("import")
    quri.model = model
    assert quri.run("send", "--name", "cheap", "--change", "model", "--only", "1") == code


def test_続きから送りonlyなら送り直す(quri):
    quri.run("import")
    quri.set_top_k(3)
    quri.run("send", "--name", "topk3", "--change", "topk", "--only", "1")
    quri.run("send", "--name", "topk3", "--change", "topk")
    assert len(quri.bodies) == 5
    quri.run("send", "--name", "topk3", "--change", "topk", "--only", "1", "--repeat", "2")
    assert len(quri.bodies) == 7
    records = run.latest_records("topk3")["1"]
    # 2 回送ったときは、1 回あたりの平均にする
    assert len(records) == 2 and run.case_totals(records)["elapsed_s"] == 6.0


def test_同じ名前に別の条件の結果を混ぜない(quri):
    quri.run("import")
    quri.set_top_k(3)
    quri.run("send", "--name", "topk", "--change", "topk", "--only", "1")
    quri.set_top_k(4)
    assert quri.run("send", "--name", "topk", "--change", "topk") == 1
    assert len(quri.bodies) == 1


def test_エラーが3問続くと止まる(quri):
    quri.run("import")
    quri.set_top_k(3)
    quri.always_fail = True
    assert quri.run("send", "--name", "topk3", "--change", "topk") == 1
    assert len(quri.bodies) == 3


def test_確認だけなら送らず取り込みは二度しない(quri):
    quri.run("import")
    assert quri.run("send", "--name", "before", "--only", "1", "--dry-run") == 0
    assert quri.bodies == []
    assert quri.run("import") == 1


@pytest.mark.parametrize("problem", ["prompt", "thread"])
def test_条件がそろわない質問は送り直すまで知らせる(quri, capsys, problem):
    traces = run.read_jsonl(quri.trace_file)
    if problem == "prompt":
        traces[0]["versions"]["system_prompt_sha256"] = "old"
        expected = "1"
    else:
        # #4 を、#1 と同じスレッドで送っていた場合
        traces[3]["thread_id"] = traces[0]["thread_id"]
        expected = "4"
    quri.trace_file.write_text(to_jsonl(traces), encoding="utf-8")
    assert quri.run("import") == 0
    assert f"条件がそろっていない質問: {expected}\n" in capsys.readouterr().out
    assert quri.run("send", "--name", "before", "--only", expected) == 0
    quri.run("summary", "--after", "before")
    assert "[注意]" not in capsys.readouterr().out
