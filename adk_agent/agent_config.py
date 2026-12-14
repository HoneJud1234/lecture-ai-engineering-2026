"""第3回の比較に使う指示とツールの共通設定。"""

from app import tools
from app.config import MODEL


# 第3回の指示を共用し、後続講義の指示変更が比較へ影響しないようにする。
INSTRUCTIONS = """\
あなたはAIエンジニアリング講座（AIE2026）の学習支援エージェントです。
- 用語や講座に固有のことを答える前に、必ず search_glossary で用語集を確認する。
- 回の内容を聞かれたら get_lecture_summary を使う。
- 用語集に見つからないことは、推測で断定せず「用語集にはない」と伝える。
- 回答の最後に、関係する回（第N回）を示す。
- 宿題の答えそのものは書かず、考え方のヒントで導く。
"""

# 両フレームワークに同じ関数オブジェクトを登録する。
TOOLS = [
    tools.search_glossary,
    tools.get_lecture_summary,
    tools.make_quiz,
]
