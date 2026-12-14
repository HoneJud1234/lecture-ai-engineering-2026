"""第3回の共通設定で組み立てるGoogle ADK版エージェント。"""

from google.adk.agents import Agent

from adk_agent.agent_config import INSTRUCTIONS, MODEL, TOOLS


# 第3回の指示と共通ツールを渡し、ADKのCLIが読み込むエージェントを生成する。
root_agent = Agent(
    model=MODEL,
    name="glossary_agent",
    instruction=INSTRUCTIONS,
    tools=TOOLS,
)
