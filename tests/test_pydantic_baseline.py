"""第3回比較用CLIの複数質問実行を検証する。"""

import sys
from types import SimpleNamespace

from pydantic_ai.exceptions import ModelHTTPError

from adk_agent import pydantic_baseline


def test_main_continues_after_503(monkeypatch, capsys) -> None:
    """
    503後の継続確認テスト

    途中の質問が503で失敗しても、後続の質問を実行し、未完了を返す。
    """
    called_questions: list[str] = []

    class FakeAgent:
        """モデルAPIを呼ばない比較用エージェント。"""

        def __init__(self, *, instructions: str) -> None:
            """
            共通指示の受け取り処理

            比較用エージェントに渡された指示を保存する。

            Args:
                instructions: エージェントへ渡す指示。
            """
            self.instructions = instructions

        def tool_plain(self, tool: object) -> None:
            """
            ツール登録の代替処理

            APIを呼ばずにツール登録の呼び出しを受け取る。

            Args:
                tool: 登録するツール。
            """

        def run_sync(self, question: str, *, model: object) -> SimpleNamespace:
            """
            疑似回答の返却処理

            2問目だけ503を発生させ、それ以外には疑似回答を返す。

            Args:
                question: 実行する質問。
                model: 比較用モデル。

            Returns:
                回答文字列を持つ疑似結果。
            """
            called_questions.append(question)
            if question == "質問2":
                raise ModelHTTPError(503, "test-model")
            return SimpleNamespace(output=f"回答: {question}")

    monkeypatch.setattr(sys, "argv", ["pydantic_baseline", "質問1", "質問2", "質問3"])
    monkeypatch.setattr(pydantic_baseline, "Agent", FakeAgent)
    monkeypatch.setattr(pydantic_baseline, "build_model", lambda: object())
    monkeypatch.setattr(pydantic_baseline, "print_trace", lambda result: None)

    # Pydantic AI比較用エージェントの実行関数（main）を呼び出し、3問のうち1問が503のときの終了コードを受け取る。
    exit_code = pydantic_baseline.main()
    output = capsys.readouterr().out

    assert exit_code == 1
    assert called_questions == ["質問1", "質問2", "質問3"]
    assert "回答: 質問1" in output
    assert "503 UNAVAILABLE" in output
    assert "回答: 質問3" in output
