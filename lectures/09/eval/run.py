"""
第9回 宿題・発展: 評価用の質問を open-quri にまとめて送り、変更の前後を比べる

使い方（リポジトリのルートで実行する）:
    uv run --no-project python lectures/09/eval/run.py import                            # 変更前の記録を取り込む
    uv run --no-project python lectures/09/eval/run.py send --name topk3 --change topk   # 変更後の全問を送る
    uv run --no-project python lectures/09/eval/run.py summary --after topk3             # 秒数・トークン数を前後で比べる

質問は、画面と同じ API（POST /v1/chat）に 1 問ずつ送る。秒数とトークン数は、open-quri が書く
traces.jsonl から読む。○・△・× の判定はしない（sheet.csv を管理表に取り込み、人が判定する）。
結果は lectures/09/.log/eval/<名前>/ に保存する。教材の文章を含むので、Git の対象外の場所に置く。
"""

import argparse
import csv
import http.client
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from collections import Counter
from datetime import datetime
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
ROOT = EVAL_DIR.parents[2]
CASES = EVAL_DIR / "cases.jsonl"
BEFORE_RECORDS = EVAL_DIR / "before_records.json"
RUNS_DIR = EVAL_DIR.parent / ".log" / "eval"
DEFAULT_OPEN_QURI = ROOT.parent / "aie-exercises-2026-final-assigment" / "open-quri"
API_URL = "http://127.0.0.1:8001"

# 検索の件数を書かないときの既定値（open-quri の sqlite_retriever.py の top_k）
DEFAULT_TOP_K = 5
# 検索の件数を決めるファイルと、システムプロンプトを決めるファイル（open-quri のルートからのパス）
TOP_K_FILE = "apps/demo-api/src/main.py"
PROMPT_FILE = "packages/chat-core/src/quri_chat_core/infrastructure/pydantic_ai_engine.py"
# --change の値ごとに、トレースで変わってよい条件と、変わってよいファイル
# 検索の件数はトレースに設定が残らないので、送信前にコードから確かめる
CHANGES = {
    "none": (set(), set()),
    "topk": (set(), {TOP_K_FILE}),
    "model": ({"モデル"}, set()),
    "prompt": ({"プロンプト"}, {PROMPT_FILE}),
}
# この回数だけ続けてエラーになったら止める（キーの誤りなどで、全問を無駄に送らないため）
MAX_ERRORS_IN_A_ROW = 3


class StopRun(Exception):
    """
    実行を止める例外

    条件の違いなど、続けても比較に使えないときに送出する
    """


# ---------------------------------------------------------------- 読み書き
def read_jsonl(path: Path) -> list[dict]:
    """
    JSONL の読み込み関数

    1 行に 1 件の JSON が入ったファイルを、辞書のリストにする

    Args:
        path: 読むファイル。

    Returns:
        辞書のリスト。ファイルが無ければ空のリスト。
    """
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_text(path: Path, text: str) -> None:
    """
    テキストの保存関数

    フォルダが無ければ作り、UTF-8 で保存する

    Args:
        path: 保存先。
        text: 保存する文字列。
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def latest_records(name: str) -> dict[str, list[dict]]:
    """
    最新の結果の取り出し関数

    results.jsonl から、質問ごとに、いちばん新しく送ったときの結果だけを選ぶ

    Args:
        name: 実行の名前（例: topk3）。

    Returns:
        質問の番号をキー、結果のリストを値にした辞書。
    """
    # latest（質問ごとの最新の結果）: 送り直した質問は、後の batch（1 回の実行の時刻）で置き換わる
    latest: dict[str, list[dict]] = {}
    for record in read_jsonl(RUNS_DIR / name / "results.jsonl"):
        kept = latest.get(record["case_id"], [])
        # 同じ実行で得た結果（2 つ目の発言や 2 回目）の場合
        if kept and kept[0]["batch"] == record["batch"]:
            kept.append(record)
        # 初めての質問か、送り直した質問の場合
        else:
            latest[record["case_id"]] = [record]
    return latest


def save_records(name: str, records: list[dict]) -> None:
    """
    結果の追記関数

    results.jsonl の末尾に足す。前の結果は消さない

    Args:
        name: 実行の名前。
        records: 足す結果。
    """
    path = RUNS_DIR / name / "results.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(record, ensure_ascii=False) + "\n" for record in records)


# ---------------------------------------------------------------- 条件
def read_top_k(main_py: str) -> list[int]:
    """
    検索の件数の読み取り関数

    open-quri の main.py の文字列から、2 つの検索の top_k を読む

    Args:
        main_py: main.py の中身。

    Returns:
        言葉の検索と意味の検索の件数。例: [3, 3]
    """
    found = []
    for kind in ("Keyword", "Vector"):
        call = re.search(rf"Sqlite{kind}Retriever\(([^)]*)\)", main_py)
        if call is None:
            raise StopRun(f"{TOP_K_FILE} に Sqlite{kind}Retriever( が見つかりません")
        value = re.search(r"top_k\s*=\s*(\d+)", call.group(1))
        found.append(int(value.group(1)) if value else DEFAULT_TOP_K)
    return found


def git(open_quri: Path, *args: str) -> str:
    """
    open-quri での git の実行関数

    読むだけの git コマンドを実行し、出力を返す

    Args:
        open_quri: open-quri のフォルダ。
        *args: git に渡す引数。

    Returns:
        コマンドの出力。
    """
    try:
        done = subprocess.run(["git", *args], cwd=open_quri, capture_output=True, encoding="utf-8", check=True)
    except (OSError, subprocess.CalledProcessError) as e:
        raise StopRun(f"open-quri のフォルダで git を実行できません。--open-quri の場所を確かめてください: {open_quri}") from e
    return done.stdout


def code_conditions(open_quri: Path) -> dict:
    """
    コードの条件の収集関数

    open-quri のコミット、commit していない変更、検索の件数を集める。質問は送らない

    Args:
        open_quri: open-quri のフォルダ。

    Returns:
        commit・changed_files・diff・top_k を持つ辞書。
    """
    return {
        "commit": git(open_quri, "rev-parse", "--short", "HEAD").strip(),
        "changed_files": git(open_quri, "diff", "HEAD", "--name-only").split(),
        "diff": git(open_quri, "diff", "HEAD"),
        "top_k": read_top_k((open_quri / TOP_K_FILE).read_text(encoding="utf-8")),
    }


def check_code(code: dict, base: dict, change: str) -> None:
    """
    送信前の条件の検査関数

    変えたファイルと検索の件数が、--change のとおりかを確かめる。違えば StopRun で止める

    Args:
        code: いまのコードの条件（code_conditions の返り値）。
        base: 変更前の条件（conditions.json の中身）。
        change: 変えた所（none・topk・model・prompt）。
    """
    allowed_files = CHANGES[change][1]
    # != が True なら、変えたファイルに過不足があるので止める
    if set(code["changed_files"]) != allowed_files:
        raise StopRun(
            f"open-quri で変わっているファイルが、--change {change} の予定と違います\n"
            f"  予定: {sorted(allowed_files) or 'なし'}\n  実際: {code['changed_files'] or 'なし'}"
        )
    if code["commit"] != base["commit"]:
        raise StopRun(f"open-quri のコミットが変更前と違います（{base['commit']} → {code['commit']}）")
    if (code["top_k"] != base["top_k"]) != (change == "topk"):
        raise StopRun(f"検索の件数が予定と違います（変更前 {base['top_k']}、いま {code['top_k']}、--change {change}）")
    if code["top_k"][0] != code["top_k"][1]:
        raise StopRun(f"2 つの検索の件数がそろっていません: {code['top_k']}")


def trace_differences(trace: dict, base: dict, top_k: int, scoped: bool) -> set[str]:
    """
    トレースの条件の比較関数

    1 問のトレースを変更前の条件と比べ、違うものの名前を集める

    Args:
        trace: open-quri のトレース 1 件。
        base: 変更前の条件。
        top_k: いまの検索の件数。
        scoped: 講義のページから送った質問なら True。プロンプトに講義名が加わり、版が変わる。

    Returns:
        違った条件の名前。例: {"モデル"}
    """
    versions = trace["versions"]
    # hits（検索 1 回で返った件数の最大）: 件数の設定が、実際に効いているかを確かめるために使う
    hits = max((len(call["results"]) for call in trace["tool_calls"]), default=0)
    changed = set()
    if versions["model"] != base["model"]:
        changed.add("モデル")
    if versions["system_prompt_sha256"] != base["prompts"]["scoped" if scoped else "plain"]:
        changed.add("プロンプト")
    if versions["index"]["modified_at"] != base["index_modified_at"]:
        changed.add("索引")
    if hits > top_k:
        changed.add(f"検索の件数（設定は {top_k} 件、返ったのは {hits} 件）")
    return changed


def check_trace(trace: dict, base: dict, top_k: int, scoped: bool, change: str) -> None:
    """
    回答後の条件の検査関数

    実際に動いた条件が --change のとおりかを確かめる。違えば StopRun で止める

    Args:
        trace: open-quri のトレース 1 件。
        base: 変更前の条件。
        top_k: いまの検索の件数。
        scoped: 講義のページから送った質問なら True。
        change: 変えた所。
    """
    expected = CHANGES[change][0]
    # トレースの条件の比較関数（trace_differences）を呼び出し、変更前と違う条件の名前を受け取る
    actual = trace_differences(trace, base, top_k, scoped)
    if actual != expected:
        versions = trace["versions"]
        raise StopRun(
            f"動いた条件が、--change {change} の予定と違います（この質問の結果は保存していません）\n"
            f"  変わる予定: {sorted(expected) or 'なし'}\n  実際に違う: {sorted(actual) or 'なし'}\n"
            f"  モデル {versions['model']} ／ プロンプト {versions['system_prompt_sha256']}"
        )


# ---------------------------------------------------------------- 送信
def parse_events(lines) -> list[dict]:
    """
    応答のイベントへの変換関数

    SSE（サーバーが少しずつ送る応答の形式）の行から、data: の JSON を取り出す

    Args:
        lines: 応答の行（bytes）を順に返すもの。

    Returns:
        イベントの辞書のリスト。終わりの印 [DONE] は含めない。
    """
    events = []
    for raw in lines:
        line = raw.decode("utf-8").strip()
        if line.startswith("data: ") and line != "data: [DONE]":
            events.append(json.loads(line[len("data: "):]))
    return events


def post_chat(api_url: str, message: str, thread_id: str | None, scope: dict | None) -> list[dict]:
    """
    質問の送信関数

    画面と同じ POST /v1/chat に 1 問を送り、回答が終わるまで待つ

    Args:
        api_url: open-quri の API のアドレス。
        message: 質問。
        thread_id: 続きを送るスレッド。新しいスレッドなら None。
        scope: 講義のページの指定。指定しないなら None。

    Returns:
        応答のイベントのリスト。
    """
    body: dict = {"message": message, "request_token": str(uuid.uuid4())}
    if thread_id:
        body["thread_id"] = thread_id
    # 既存のスレッドに scope を付けると 400 になるので、新しいスレッドのときだけ付ける
    elif scope:
        body["scope"] = scope
    request = urllib.request.Request(
        f"{api_url}/v1/chat",
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    # 手元の API に送るので、プロキシの設定は使わない
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=300) as response:
            # 応答のイベントへの変換関数（parse_events）を呼び出し、応答の行からイベントのリストを受け取る
            return parse_events(response)
    except urllib.error.HTTPError as e:
        raise StopRun(f"open-quri が {e.code} を返しました: {e.read().decode('utf-8', 'replace')[:300]}") from e
    except (OSError, http.client.HTTPException) as e:
        raise StopRun(f"open-quri（{api_url}）と通信できません。pnpm dev が動いているかを確かめてください: {e}") from e


def find_trace(trace_file: Path, sequence_id: str, wait: float = 5.0) -> dict:
    """
    トレースの検索関数

    traces.jsonl から、いま送った質問の行を sequence_id（1 回のやりとりの ID）で探す

    Args:
        trace_file: open-quri の traces.jsonl。
        sequence_id: 応答の data-sequence に入っていた ID。
        wait: 書き込みを待つ秒数の上限。

    Returns:
        トレース 1 件。
    """
    deadline = time.monotonic() + wait
    while True:
        for trace in reversed(read_jsonl(trace_file)):
            if trace["sequence_id"] == sequence_id:
                return trace
        if time.monotonic() > deadline:
            raise StopRun(f"回答は返りましたが、{trace_file} に記録が見つかりません（sequence_id={sequence_id}）")
        time.sleep(0.2)


def ask_case(case: dict, api_url: str, trace_file: Path) -> list[dict]:
    """
    1 問の送信関数

    新しいスレッドで 1 問を送る。発言が 2 つある質問は、同じスレッドで続けて送る

    Args:
        case: cases.jsonl の 1 件。
        api_url: open-quri の API のアドレス。
        trace_file: open-quri の traces.jsonl。

    Returns:
        発言ごとの結果。途中でエラーになったら、そこまでの結果。
    """
    results = []
    thread_id = None
    for turn, message in enumerate(case["turns"], 1):
        # 質問の送信関数（post_chat）を呼び出し、質問・スレッド・講義の指定を渡して、応答のイベントを受け取る
        events = post_chat(api_url, message, thread_id, case["scope"])
        # by_type（種類ごとの最後のイベント）: 例 {"data-thread": {...}, "finish": {...}}
        by_type = {event["type"]: event for event in events}
        if "data-thread" in by_type:
            thread_id = by_type["data-thread"]["data"]["threadId"]
        result = {"turn": turn, "status": "ok", "error": None, "sources": [], "trace": None}
        results.append(result)
        # エラーが返ったか、途中で切れた場合
        if "error" in by_type or "finish" not in by_type:
            error = by_type.get("error", {"errorCode": "stream_closed", "errorText": "応答が途中で切れた"})
            result.update(status="error", error=f"{error['errorCode']}: {error['errorText']}")
            break
        result["sources"] = [
            {"title": event.get("title", ""), "page": event.get("pageNumber")}
            for event in events
            if event["type"] == "source-document"
        ]
        # トレースの検索関数（find_trace）を呼び出し、ID を渡して、秒数とトークン数の入った 1 件を受け取る
        result["trace"] = find_trace(trace_file, by_type["data-sequence"]["data"]["sequenceId"])
    return results


# ---------------------------------------------------------------- 出力
def write_sheet(name: str, cases: list[dict]) -> Path:
    """
    判定用の表の作成関数

    送った質問の回答を、管理表に取り込める CSV にする。判定に影響しないよう、変更前の判定は載せない

    Args:
        name: 実行の名前。
        cases: 全部の質問。

    Returns:
        保存した CSV のパス。
    """
    # 最新の結果の取り出し関数（latest_records）を呼び出し、質問の番号ごとの結果を受け取る
    latest = latest_records(name)
    rows = []
    for case in cases:
        records = [r for r in latest.get(case["id"], []) if r["source"] == "send"]
        for round_no in sorted({r["round"] for r in records}):
            turns = [r for r in records if r["round"] == round_no]
            answers = [r["trace"]["answer"] if r["trace"] else f"（回答なし）{r['error']}" for r in turns]
            sources = [f"{s['title']} p.{s['page']}" if s["page"] else s["title"] for r in turns for s in r["sources"]]
            # 発言が 2 つある質問の場合だけ、何回目かの見出しを付ける
            if len(case["turns"]) > 1:
                answers = [f"【{r['turn']}回目】\n{answer}" for r, answer in zip(turns, answers)]
            rows.append([
                case["id"], round_no, "\n↓\n".join(case["turns"]), case["reference"]["expected"],
                "\n\n".join(answers), "\n".join(sources), "", "",
            ])
    path = RUNS_DIR / name / "sheet.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        # utf-8-sig は、Excel でも文字化けしないように先頭に印を付ける文字コード
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["#", "回", "質問", "正解", "回答", "引用元", "判定", "一言メモ"])
            writer.writerows(rows)
    except PermissionError as e:
        raise StopRun(f"{path} を保存できません。表計算ソフトで開いていれば閉じて、同じコマンドを実行してください") from e
    return path


def case_totals(records: list[dict]) -> dict | None:
    """
    1 問の合計の計算関数

    発言ごとの秒数・トークン数を足し、複数回送ったときは 1 回あたりの平均にする

    Args:
        records: 1 問の結果。

    Returns:
        elapsed_s・input_tokens・output_tokens を持つ辞書。回答が返らなかった回があれば None。
    """
    if not records or any(r["status"] != "ok" for r in records):
        return None
    rounds = len({r["round"] for r in records})
    return {
        "elapsed_s": sum(r["trace"]["elapsed_s"] for r in records) / rounds,
        "input_tokens": sum(r["trace"]["usage"]["input_tokens"] for r in records) / rounds,
        "output_tokens": sum(r["trace"]["usage"]["output_tokens"] for r in records) / rounds,
    }


def build_summary(cases: list[dict], before: dict, after: dict, names: tuple[str, str]) -> str:
    """
    前後の比較の作成関数

    前後の両方で回答が返った質問だけを使って、秒数とトークン数の合計を比べる

    Args:
        cases: 全部の質問。
        before: 変更前の結果（latest_records の返り値）。
        after: 変更後の結果。
        names: 変更前と変更後の名前。

    Returns:
        Markdown の文字列。
    """
    ids = [case["id"] for case in cases]
    # 1 問の合計の計算関数（case_totals）を呼び出し、質問ごとの秒数・トークン数を受け取る（回答なしは None）
    before_totals = {i: case_totals(before.get(i, [])) for i in ids}
    after_totals = {i: case_totals(after.get(i, [])) for i in ids}
    missing = [f"#{i}" for i in ids if i not in after]
    # paired（比べられる質問）: 前後の両方で回答が返ったもの
    paired = [i for i in ids if before_totals[i] and after_totals[i]]
    lines = [f"# {names[0]} と {names[1]} の比較", ""]
    if missing:
        lines += [f"**まだ送っていない質問があります: {'、'.join(missing)}**", ""]
    lines += [
        f"前後の両方で回答が返った {len(paired)} 問の合計（{len(ids)} 問中）", "",
        f"| | {names[0]} | {names[1]} | 増減 |", "|---|---|---|---|",
    ]
    for key, label, digits in (("elapsed_s", "秒数", 1), ("input_tokens", "入力トークン", 0), ("output_tokens", "出力トークン", 0)):
        b = sum(before_totals[i][key] for i in paired)
        a = sum(after_totals[i][key] for i in paired)
        change = f"{(a - b) / b * 100:+.1f}%" if b else "—"
        lines.append(f"| {label} | {b:,.{digits}f} | {a:,.{digits}f} | {change} |")
    lines += ["", "回答が返らなかった質問（合計には入れない。判定の件数には入れる）", ""]
    for name, records, totals in ((names[0], before, before_totals), (names[1], after, after_totals)):
        failed = [f"#{i}" for i in ids if i in records and totals[i] is None]
        lines.append(f"- {name}: {len(failed)} 問{'（' + '、'.join(failed) + '）' if failed else ''}")
    lines += ["", "質問ごとの値", "", "| # | 秒数 | 入力トークン | 出力トークン |", "|---|---|---|---|"]
    for i in paired:
        b, a = before_totals[i], after_totals[i]
        lines.append(
            f"| {i} | {b['elapsed_s']:.1f} → {a['elapsed_s']:.1f} | {b['input_tokens']:,.0f} → {a['input_tokens']:,.0f} "
            f"| {b['output_tokens']:,.0f} → {a['output_tokens']:,.0f} |"
        )
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- コマンド
def load_base(name: str) -> dict:
    """
    変更前の条件の読み込み関数

    import で保存した conditions.json を読む

    Args:
        name: 変更前の実行の名前。

    Returns:
        変更前の条件。
    """
    path = RUNS_DIR / name / "conditions.json"
    if not path.exists():
        raise StopRun(f"{path} がありません。先に import を実行してください")
    return json.loads(path.read_text(encoding="utf-8"))


def need_resend(records: list[dict], cases: list[dict], base: dict) -> list[str]:
    """
    送り直しが必要な質問の検出関数

    変更前の記録から、条件が違う質問と、別の質問と同じスレッドで送った質問を探す

    Args:
        records: 変更前の結果。
        cases: 全部の質問。
        base: 変更前の条件。

    Returns:
        質問の番号のリスト。例: ["7", "25"]
    """
    scoped = {case["id"]: bool(case["scope"]) for case in cases}
    # first_case（スレッドで最初に送った質問）: 2 問目以降は、前の会話の影響を受けるので送り直す
    first_case: dict[str, str] = {}
    again = set()
    for r in sorted((r for r in records if r["trace"]), key=lambda r: r["trace"].get("ts", "")):
        # トレースの条件の比較関数（trace_differences）を呼び出し、変更前の条件と違うものの名前を受け取る
        if trace_differences(r["trace"], base, base["top_k"][0], scoped[r["case_id"]]):
            again.add(r["case_id"])
        if first_case.setdefault(r["trace"]["thread_id"], r["case_id"]) != r["case_id"]:
            again.add(r["case_id"])
    return [case["id"] for case in cases if case["id"] in again]


def command_import(args: argparse.Namespace, cases: list[dict]) -> None:
    """
    変更前の記録の取り込み処理

    基礎・実装で判定に使ったトレースを選び、変更前の結果として保存する。質問は送らない

    Args:
        args: コマンドの引数。
        cases: 全部の質問。
    """
    if (RUNS_DIR / args.name / "results.jsonl").exists():
        raise StopRun(f"{args.name} はもう取り込まれています。送り直した結果を消さないよう、何もせずに止めます")
    # コードの条件の収集関数（code_conditions）を呼び出し、open-quri のコミットや検索の件数を受け取る
    code = code_conditions(args.open_quri)
    if code["changed_files"]:
        raise StopRun(f"open-quri に変更が残っています。変更前の状態に戻してください: {code['changed_files']}")
    traces = {t["sequence_id"]: t for t in read_jsonl(args.trace_file)}
    record_ids = json.loads(BEFORE_RECORDS.read_text(encoding="utf-8"))
    batch = datetime.now().isoformat(timespec="microseconds")
    records = []
    # prompts（プロンプトの版の件数）: いちばん多い版を、変更前の版とみなす
    prompts = {"plain": Counter(), "scoped": Counter()}
    for case in cases:
        common = {"case_id": case["id"], "round": 1, "batch": batch, "source": "import", "sources": []}
        ids = record_ids[case["id"]]
        # トレースが残っていない（回答が返らなかった）質問の場合
        if not ids:
            records.append({**common, "turn": 1, "status": "error", "error": "変更前に回答が返らなかった", "trace": None})
        for turn, sequence_id in enumerate(ids, 1):
            trace = traces.get(sequence_id)
            if trace is None:
                raise StopRun(f"#{case['id']} の記録が {args.trace_file} にありません（sequence_id={sequence_id}）")
            if trace["question"] != case["turns"][turn - 1]:
                raise StopRun(f"#{case['id']} の質問が、変更前に送った文と違います")
            prompts["scoped" if case["scope"] else "plain"][trace["versions"]["system_prompt_sha256"]] += 1
            records.append({**common, "turn": turn, "status": "ok", "error": None, "trace": trace})
    versions = [r["trace"]["versions"] for r in records if r["trace"]]
    base = {
        **code,
        "model": Counter(v["model"] for v in versions).most_common(1)[0][0],
        "index_modified_at": versions[-1]["index"]["modified_at"],
        "prompts": {key: counter.most_common(1)[0][0] for key, counter in prompts.items()},
    }
    save_records(args.name, records)
    write_text(RUNS_DIR / args.name / "conditions.json", json.dumps(base, ensure_ascii=False, indent=4) + "\n")
    print(f"[取り込み] {len(cases)} 問（トレース {len(versions)} 件）→ {RUNS_DIR / args.name}")
    print(f"[変更前の条件] モデル {base['model']} ／ プロンプト {base['prompts']['plain']} ／ "
          f"検索の件数 {base['top_k'][0]} ／ コミット {base['commit']}")
    # 送り直しが必要な質問の検出関数（need_resend）を呼び出し、結果と条件を渡して、質問の番号を受け取る
    again = need_resend(records, cases, base)
    if again:
        only = ",".join(again)
        print(f"[送り直しが必要] 条件がそろっていない質問: {only}")
        print(f"  次に実行する: uv run --no-project python lectures/09/eval/run.py send --name {args.name} --only {only}")


def command_send(args: argparse.Namespace, cases: list[dict]) -> None:
    """
    質問の送信処理

    条件を確かめてから 1 問ずつ送り、1 問ごとに結果を保存する

    Args:
        args: コマンドの引数。
        cases: 全部の質問。
    """
    # 変更前の条件の読み込み関数（load_base）を呼び出し、モデル・プロンプト・検索の件数などを受け取る
    base = load_base(args.base)
    if (args.name == args.base) != (args.change == "none"):
        raise StopRun(f"変更後は {args.base} 以外の名前にして、--change で topk・model・prompt のどれを変えたかを指定してください")
    # コードの条件の収集関数（code_conditions）を呼び出し、変えたファイルと検索の件数を受け取る
    code = code_conditions(args.open_quri)
    # 送信前の条件の検査関数（check_code）を呼び出し、変えた所が予定と違えばここで止める
    check_code(code, base, args.change)
    conditions = {**code, "change": args.change}
    conditions_path = RUNS_DIR / args.name / "conditions.json"
    if args.change != "none" and conditions_path.exists():
        if json.loads(conditions_path.read_text(encoding="utf-8")) != conditions:
            raise StopRun(f"{args.name} には、別の条件の結果があります。--name を別の名前にしてください")

    if args.only:
        wanted = {i.strip().lstrip("#") for i in args.only.split(",")}
        unknown = wanted - {case["id"] for case in cases}
        if unknown:
            raise StopRun(f"cases.jsonl に無い番号です: {sorted(unknown)}")
        targets = [case for case in cases if case["id"] in wanted]
    # 番号の指定が無い場合は、まだ結果が無い質問だけを送る（途中で止まっても続きから始められる）
    else:
        done = latest_records(args.name)
        targets = [case for case in cases if case["id"] not in done]
    messages = sum(len(case["turns"]) for case in targets) * args.repeat
    print(f"[条件] 変えた所 {args.change} ／ 検索の件数 {code['top_k'][0]} ／ 変えたファイル {code['changed_files'] or 'なし'}")
    print(f"[送信] {len(targets)} 問 × {args.repeat} 回（送る質問の文は {messages} 件）")
    if args.dry_run:
        print("[確認だけ] 質問は送っていません")
        return

    batch = datetime.now().isoformat(timespec="microseconds")
    errors_in_a_row = 0
    for case in targets:
        records = []
        for round_no in range(1, args.repeat + 1):
            # 1 問の送信関数（ask_case）を呼び出し、発言ごとの回答・引用元・トレースを受け取る
            for result in ask_case(case, args.api_url, args.trace_file):
                if result["trace"]:
                    # 回答後の条件の検査関数（check_trace）を呼び出し、動いた条件が予定と違えばここで止める
                    check_trace(result["trace"], base, code["top_k"][0], bool(case["scope"]), args.change)
                records.append({"case_id": case["id"], "round": round_no, "batch": batch, "source": "send", **result})
        # 条件を確かめた後で保存するので、条件の違う結果は残らない
        if args.change != "none":
            write_text(conditions_path, json.dumps(conditions, ensure_ascii=False, indent=4) + "\n")
        save_records(args.name, records)
        failed = [r["error"] for r in records if r["status"] != "ok"]
        seconds = sum(r["trace"]["elapsed_s"] for r in records if r["trace"])
        print(f"  #{case['id']:<3} {'回答なし  ' + failed[0] if failed else f'回答あり  {seconds:.1f} 秒'}", flush=True)
        errors_in_a_row = errors_in_a_row + 1 if failed else 0
        if errors_in_a_row == MAX_ERRORS_IN_A_ROW:
            raise StopRun(f"{MAX_ERRORS_IN_A_ROW} 問続けて回答が返りませんでした。pnpm dev のターミナルのエラーを確かめてください")
    # 判定用の表の作成関数（write_sheet）を呼び出し、管理表に取り込む CSV のパスを受け取る
    print(f"[判定用の表] {write_sheet(args.name, cases)}")


def command_summary(args: argparse.Namespace, cases: list[dict]) -> None:
    """
    前後の比較の表示処理

    秒数とトークン数の比較を表示し、summary.md に保存する

    Args:
        args: コマンドの引数。
        cases: 全部の質問。
    """
    before, after = latest_records(args.base), latest_records(args.after)
    if not before or not after:
        raise StopRun(f"{args.base} か {args.after} の結果がありません")
    # 送り直しが必要な質問の検出関数（need_resend）を呼び出し、変更前にまだ残っている番号を受け取る
    again = need_resend([r for records in before.values() for r in records], cases, load_base(args.base))
    if again:
        print(f"[注意] 変更前の {'、'.join('#' + i for i in again)} は、条件がそろっていません。送り直してから比べてください\n")
    # 前後の比較の作成関数（build_summary）を呼び出し、Markdown の表を受け取る
    text = build_summary(cases, before, after, (args.base, args.after))
    write_text(RUNS_DIR / args.after / "summary.md", text)
    # 課題文の jq で検算できるように、使った結果のトレースだけを名前ごとに保存する
    for name, latest in ((args.base, before), (args.after, after)):
        traces = [r["trace"] for records in latest.values() for r in records if r["trace"]]
        write_text(RUNS_DIR / name / "traces.jsonl", "".join(json.dumps(t, ensure_ascii=False) + "\n" for t in traces))
    print(text)
    print(f"[保存] {RUNS_DIR / args.after / 'summary.md'}")


def main(argv: list[str] | None = None) -> int:
    """
    コマンドの入口の関数

    引数を読み、import・send・summary のどれかを実行する

    Args:
        argv: 引数のリスト。None ならコマンドラインから読む。

    Returns:
        終了コード。0 は成功、1 は途中で止めたことを表す。
    """
    # Windows の既定の文字コードでは表示できない文字があるので、UTF-8 で出す
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="評価用の質問を open-quri に送り、変更の前後を比べる")
    parser.add_argument("--open-quri", type=Path, default=Path(os.environ.get("OPEN_QURI_DIR", DEFAULT_OPEN_QURI)),
                        help="open-quri のフォルダ（環境変数 OPEN_QURI_DIR でも指定できる）")
    parser.add_argument("--api-url", default=API_URL, help="open-quri の API のアドレス")
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("import", help="変更前の記録を取り込む（質問は送らない）")
    p.add_argument("--name", default="before", help="保存する名前（既定 before）")

    p = commands.add_parser("send", help="質問を送る（料金がかかる）")
    p.add_argument("--name", required=True, help="結果の名前（例 topk3）")
    p.add_argument("--change", choices=list(CHANGES), default="none", help="変更前から変えた所")
    p.add_argument("--base", default="before", help="変更前の名前（既定 before）")
    p.add_argument("--only", help="送る質問の番号（例 7,8）。結果があっても送り直す")
    p.add_argument("--repeat", type=int, default=1, help="1 問を送る回数（既定 1）")
    p.add_argument("--dry-run", action="store_true", help="条件と送る数を確かめるだけで、質問は送らない")

    p = commands.add_parser("summary", help="秒数とトークン数を前後で比べる")
    p.add_argument("--after", required=True, help="変更後の名前")
    p.add_argument("--base", default="before", help="変更前の名前（既定 before）")

    args = parser.parse_args(argv)
    if getattr(args, "repeat", 1) < 1:
        parser.error("--repeat は 1 以上にしてください")
    args.trace_file = args.open_quri / "apps" / "demo-api" / "data" / "traces.jsonl"
    cases = read_jsonl(CASES)
    try:
        {"import": command_import, "send": command_send, "summary": command_summary}[args.command](args, cases)
    except StopRun as e:
        print(f"[停止] {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
