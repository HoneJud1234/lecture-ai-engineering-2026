"""第3回の条件でPydantic AI版を実行する比較用CLI。"""

import argparse

from pydantic_ai import Agent
from pydantic_ai.exceptions import ModelHTTPError

from adk_agent.agent_config import INSTRUCTIONS, TOOLS
from app.agent import build_model, print_trace


def main() -> int:
    """
    Pydantic AI比較用エージェントの実行関数

    第3回の指示と共通ツールを使って各質問に回答し、実行履歴を表示する。

    Returns:
        すべての質問に回答できた場合は0、503で未完了の質問があれば1。
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("questions", nargs="+", help="学習支援エージェントへの質問（複数指定可）")
    args = parser.parse_args()

    # 第3回の指示と3つの関数だけでエージェントを組み立てる。
    agent = Agent(instructions=INSTRUCTIONS)
    for tool in TOOLS:
        agent.tool_plain(tool)

    # モデル生成関数（build_model）を呼び出し、講座の設定とAPIキーからGoogleModelを受け取る。
    model = build_model()
    failed_questions = 0
    for index, question in enumerate(args.questions, start=1):
        print(f"\n=== 質問{index}: {question} ===")
        try:
            # エージェント実行関数（run_sync）を呼び出し、質問とモデルを渡して独立した回答結果を受け取る。
            result = agent.run_sync(question, model=model)
        except ModelHTTPError as error:
            if error.status_code != 503:
                raise
            print("[error] 503 UNAVAILABLE: この質問は未完了。時間をおいて、この質問だけ再実行する。")
            failed_questions += 1
            continue
        print(result.output)

        # トレース表示関数（print_trace）を呼び出し、回答結果を渡してツール呼び出しと使用量を表示する。
        print_trace(result)

    return 1 if failed_questions else 0


if __name__ == "__main__":
    # Pydantic AI比較用エージェントの実行関数（main）を呼び出し、CLIの質問に対する回答と履歴を表示する。
    raise SystemExit(main())
