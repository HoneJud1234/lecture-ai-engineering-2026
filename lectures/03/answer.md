# 第3回 解答

## 演習

- 第1回（素のLLM）とエージェントの回答の違い：
  - 素のLLM（`app.ask`）は「3レベル」の意味を特定できず、一般的な分類を推測して説明した。
  - エージェントは用語集を検索し、宿題の「基礎・実装・発展」の3段階と説明した。どれか1つに取り組めば完了という点も回答した。
- `--trace` で見えたツール呼び出し（ツール名と引数）：
  - `search_glossary({'query': 'LoRA'})`
  - `search_glossary({'query': 'QLoRA'})`
- 1つの質問での LLM 呼び出し回数（`requests`）：
  - `2` 回（`tool_calls` も `2`）
- 追加したツールと、docstring に書いた説明：
  - `make_quiz(lecture: int) -> str` を追加し、エージェントに登録した。
  - 指定した回の用語から1つをランダムに選び、「用語の意味は？」という問題と定義をJSON文字列で返す。
  - docstringには、「第2回の確認問題を出して」のように講座の用語を出題するときに使うことと、`lecture` に対象回を整数で指定することを書いた。
  - 実行時は `make_quiz({'lecture': 2})` が呼ばれ、「過学習」の問題と定義が返った。

## 宿題

- 取り組んだレベル：基礎
- やったこと：
    - 1. INSTRUCTIONS から「必ず search_glossary で用語集を確認する」の行を消すと、検索せずに答えるようになるか
    - 2. search_glossary の docstring の「query には調べたい用語を1つだけ入れる」を「まとめて入れる」に変えると、検索の回数や引数がどう変わるか
    - 3. INSTRUCTIONS の「回答の最後に、関係する回（第N回）を示す」を別の指示（例：「最後に確認問題を1問出す」）に変えると、回答がどう変わるか
    - 4. INSTRUCTIONS を消して、最初に日付を出力してと書いた。(変更が本当に効いているか確認するため)
    - 5. モデルを`gemini-3.5-flash-lite`から`gemini-3.6-flash`に変更した。
      ```bash
      AIE_MODEL=gemini-3.6-flash uv run python -m app.agent --trace "第3回の内容から確認問題を1問出して"
      ```
- 結果：
    - `gemini-3.5-flash-lite`
        - 変更前後とも確認問題が出力された。`make_quiz({'lecture': 2})` が1回呼ばれ、`tool_calls=1`、`requests=2`。`search_glossary` は呼ばれなかった。
        - 変更前の出題語は「過学習」。変更後の6回は「事前学習」「ランク」「エポック」「LoRA」「QLoRA」「SFT」だった。
        - 日付を最初に出す指示を追加した後、回答の冒頭に日付が表示されたので変更は聞いていることを確認した。
    - `gemini-3.6-flash`
        - モデルを変えると、同じ質問で `make_quiz({'lecture': 2})` の後に `search_glossary({'query': 'ファインチューニング'})` も呼ばれた。`tool_calls=2`、`requests=3`。
- 気づき・疑問：
    - `gemini-3.5-flash-lite` は確認問題を求める質問と `make_quiz` のdocstringに沿って出題したと考えられる。質問とdocstringがツール選択に影響するため、1〜3の変更だけによる検索行動の変化は確認できなかった。
    - INSTRUCTIONS の変更が効いているのか確認するための指示変更が出力に反映されることを確認できた。
    - `gemini-3.6-flash` では同じ質問で `search_glossary` も呼ばれた。モデルによってツールの選び方が異なることが分かった。

---

- 取り組んだレベル：実装
- やったこと：
    - `save_learning_log` ツールを追加し、エージェントに `requires_approval=True` で登録した。
    - 保存を依頼すると、LLMが記録本文 `content` と内容を表すタイトル `title` をツール引数として作るよう指示した。
    - 保存前に保存先・タイトル・本文を表示し、利用者が許可したときだけ `learning_log/` に保存するようにした。
    - ファイル名は日時とタイトルから作り、Pythonで記号を整形する。同名ファイルがある場合は上書きしない。
- 結果：
    - 許可するとMarkdownの学習記録が保存され、拒否または確認の中断時は保存されないことをテストで確認した。
    - タイトルをファイル名に使うこと、記号の整形、同名ファイルを上書きしないこともテストした。
    - `uv run pytest -q` は44件成功した。
- 気づき・疑問：
    - タイトルの内容を考えるのはLLMで、Python側は受け取ったタイトルをファイル名向けに整えて保存する。役割が分かれている。
    - 保存のように取り消しにくい操作では、ツールを実行する前に内容を人が確認する仕組みが必要だと分かった。

---

- 取り組んだレベル：発展a
- やったこと：
    - 最初に、Google ADK についての調査をChatGPTで行い、壁打ちもしながら調査結果をレポートとしてまとめた。
    - 調査結果をもとに、手順書を作成し、手順に沿って、動作確認を行った。
    - 第3回の指示と既存の3ツールを共通設定にまとめ、Pydantic AI版とGoogle ADK版のエージェントを作成した。
    - 両版に「LoRAとQLoRAの違いは？」と質問して回答を比較した。
- 結果：
    - 実行前の確認
        - ADK版の `agent.py` と `__init__.py` は `py_compile` が通った。`root_agent` の名前は `glossary_agent`、モデル名は `gemini-3.5-flash-lite` と表示された。
    - 初回のPydantic AI版の実行
        - 「LoRAとQLoRAの違いは？」には回答し、`search_glossary({'query': 'LoRA QLoRA'})` を呼び出した。モデル応答は2回だった。
        - 別の実行のQ1「3レベル」には、`search_glossary({'query': '3レベル'})` を使い、3段階と完了条件を回答した。
        - 続くQ2で `503 UNAVAILABLE` が返り、当時のCLIはQ3・Q4を実行せず終了した。この実行のQ2～Q4は未取得。Q2は上記の別実行で回答済み。
    - 4問の比較。Pydantic AI版は `AIE_API_TIER=paid` で各質問を独立に実行し、ADK Web版は同じセッションで続けて質問した。

      | 質問 | Pydantic AI版（今回のpaid再実行） | ADK Web版 | 確認したツール・引数 |
      |---|---|---|---|
      | 宿題の「3レベル」とは？ | 基礎・実装・発展の3段階と、どれか1つで完了することを説明 | 同じ3段階と完了条件を説明 | 両版とも `search_glossary`、`query: '3レベル'` |
      | LoRAとQLoRAの違いは？ | QLoRAはベースモデルの重みを量子化してメモリを節約すると説明 | 同じ違いを説明 | 両版とも `search_glossary`、`query: 'LoRA QLoRA'` |
      | 第3回では何を学びますか？ | AIエージェントの構造、ツール、演習内容を説明 | モデル・ループ・ツール、演習などを説明 | 両版とも `get_lecture_summary`、`lecture: 3` |
      | 第2回から確認問題を1問 | 「学習率」の意味を問い、答えは伏せた | 「学習率」の意味を問い、答えは伏せた | 両版とも `make_quiz`、`lecture: 2` |

    - Pydantic AI版の追加実行
        - 今回のpaid再実行は4問とも成功し、各質問のモデル応答は2回だった。前のpaid実行も4問成功したが、Q4では「ランク（LoRAのr）」を選択式で出題した。
        - free設定の4問連続実行ではQ1・Q2が成功し、Q3は `503 UNAVAILABLE` で未完了と表示された。その後もQ4へ進み、「ファインチューニング」の問題を答えを伏せて出題した。成功した3問のモデル応答は各2回。終了コードは未確認。
    - ADK版で確認したこと
        - CLI版はLoRAとQLoRAの違いを量子化の有無として説明し、末尾に「関係する回：第2回」と表示した。
        - Web UIのEventsでは4問とも質問、ツール呼び出し、ツール結果、最終回答を確認した。Q1のツール結果本文は未確認。Q2の結果にはLoRA・QLoRAの定義、Q3には第3回の講義概要、Q4には「学習率」の問題と答えが含まれた。
        - TracesではQ1のモデル呼び出し2回と `search_glossary` 実行1回を確認した。Q2～Q4のモデル呼び出し回数は未計測。
    - 検証
        - 開発コンテナの `uv run --locked pytest -q` は68件成功した。
        - `git diff HEAD -- app/ pyproject.toml uv.lock` と `git diff --check` に出力はなかった。
- 気づき・疑問：
    - 指示とツールの渡し方
        - Pydantic AI版は `Agent(instructions=INSTRUCTIONS)` を作り、各関数を `agent.tool_plain(tool)` で登録して `run_sync(question, model=model)` で実行した。
        - ADK版は `Agent(instruction=INSTRUCTIONS, tools=TOOLS, model=MODEL)` に指示とツールをまとめて渡し、`adk run` または `adk web` が `root_agent` を読み込んだ。
        - 指示と3つのツール関数は両版とも共通設定の同じものを使った。
        - 現在の `app.agent` は第5回の指示を使い、`search_materials` なども登録している。そのまま比較すると指示と使えるツールまで変わるため、第3回用の共通設定とPydantic AI比較用の実行入口を別に作った。
    - 実行方法から分かったこと
        - Pydantic AI比較用CLIは、受け取った各質問について `run_sync` を呼び、回答とツールのトレースを表示した。前の質問の会話履歴は次の質問に渡していない。
        - ADK版の `agent.py` はエージェントの設定を定義し、質問の受付と実行は `adk run` または `adk web` に任せた。Web UIでは会話をセッションとして続けられ、質問からツール呼び出し、結果、回答までをEventsで追えた。
        - 調査ではPydantic AIの型を使った開発と、ADKのセッション・状態管理も比べた。ただし今回の実装は、Pydantic AIの依存性注入やADKの状態更新を使っていないため、その機能の優劣はこの実行からは判断できない。
    - 演習と同じ質問「LoRAとQLoRAの違いは？」の比較
        - Pydantic AI版もADK版も、「LoRAは元の重みを固定し、追加した小さな行列を学習する。QLoRAは元の重みを量子化し、さらにメモリを節約する」と答えた。説明の中心は同じだった。
        - 違ったのは言葉の選び方や末尾の表記。Pydantic AI版のある実行では「（関連回：第2回）」、ADKのCLI版では「関係する回：第2回」と表示された。
    - 確認問題「第2回の内容から1問出して」の比較
        - 前のPydantic AI版の実行では「ランク（LoRAのr）」の選択問題が出た。今回のPydantic AI版とADK Web版では、どちらも「学習率」の意味を問う問題が出た。
        - `make_quiz` は候補から出題語を選ぶため、実行ごとに問題が変わる。この結果だけでは、どちらのフレームワークの回答が優れているかは分からない。

---

- 取り組んだレベル：発展b
- やったこと：
    - Pi（パイ）の実行
        - ホスト側の設定と分けて試すため、Pi用の開発コンテナを用意した。
        - コンテナ内で Node.js v24.24.0、uv 0.12.3、Piの設定先 `/home/vscode/.pi/agent` に書き込めることを確認した。
        - 公開版のバージョンと必要なNode.jsのバージョンを確認し、Pi 1.10.0を `--ignore-scripts` 付きでインストールした。
        - リポジトリの外にあるコンテナ内の `~/pi-lab` を作業場所にし、Piを起動した。
        - `answer.txt` に `30` と改行だけを保存するよう依頼し、続けてその1行を `計算結果: 30` に変更するよう依頼した。
    - 調査
        - ChatGPT に、以下の表形式で調査・整理するように指示し、Pydantic AI版の `INSTRUCTIONS` と Pi の `system-prompt.ts` の内容を比較した。
        - Deepwiki を使って、Pi のシステムプロンプトを調査した。
            - 最終出力関数から逆順にたどった全体像
            ```
            buildSystemPrompt  
                → buildSystemPromptState   (L219)  セクション or 不透明文字列を返す  
                    → buildSystemPromptSections (L146)  本体: セクションを組み立てる  
                    → normalizeBuildSystemPromptOptions (L72)  入力の正規化  
                    → buildRules (L101) / renderProjectContext (L92) / renderModel (L140)  部品  
            ```
        - `buildSystemPromptSections `関数は、`SystemPromptSections `型のオブジェクト`sections`を返す。
            - TypeScript の組み込みユーティリティ型`Record`(「キーの型」と「値の型」を指定してオブジェクト型を作る)
            - 以下の出力で、システムプロンプトを組み立てている。`preamble(前文・序文・導入文)`キー以外は、XML形式のタグを付与している。
                ```json
                    {  
                        preamble: "You are a coding assistant running inside pi, ...",  
                        tools: "<tools>- read: ...- bash: ...Additional tools may be available.</tools>",  
                        rules: "<rules>- Use bash for file operations...- Be concise...</rules>",  
                        docs: "<docs>Pi documentation...</docs>",  
                        project_context: "<project_context>...</project_context>",  
                        skills: "<skills>...</skills>",  
                        model: "<model>You are powered by the model ...</model>",  
                        cwd: "<cwd>/home/user/project</cwd>",  
                    }
                ```
                ```typescript
                // イメージ
                const sections: SystemPromptSections = {
                    preamble: "エージェントの役割・目的",
                    tools: "<tools>利用可能なツールの一覧</tools>",
                    rules: "<rules>行動ルール</rules>",
                    docs: "<docs>ドキュメントの参照ルール</docs>",
                    addendum: "<addendum>追加指示</addendum>",
                    project_context: "<project_context>AGENTS.mdなどの内容</project_context>",
                    skills: "<skills>利用可能なSkillsの情報</skills>",
                    model: "<model>モデル情報</model>",
                    cwd: "<cwd>現在の作業ディレクトリ</cwd>"
                };
                ```
                - LLMに渡すときのイメージ
                ```text
                エージェントの役割・目的

                <tools>
                ツール一覧
                </tools>

                <rules>
                行動ルール
                </rules>

                <docs>
                ドキュメント参照ルール
                </docs>

                <project_context>
                プロジェクト固有の指示
                </project_context>

                <skills>
                利用可能なSkills
                </skills>

                <cwd>
                現在の作業ディレクトリ
                </cwd>
                ```
    - pi を実際に動かす
        - 環境セットアップの手順書を作り、Pi用のDockerコンテナを立ち上げた。コンテナ内にPi coding-agentをインストールし、`pi` コマンドで起動した。
        - 起動したPiにファイルの作成と編集を依頼し、ファイルを変更されることを確認した。
- 結果：
    - INSTRUCTIONSとPiの比較
        | 項目          | 自分のINSTRUCTIONS                                                        | Pi（ソースコード原文）                                                                                                                                                                                                                                                                                                                                        | Pi（日本語訳）                                                                         | 内容                                          |
        | ----------- | ---------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- | ------------------------------------------- |
        | 役割・目的       | あなたはAIエンジニアリング講座（AIE2026）の学習支援エージェントです。                                | You are a coding assistant running inside pi, a coding agent harness. Help users inspect files, run commands, and modify code. [L174–175](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L174-L175)                                      | あなたはコーディングエージェントハーネスであるPi内で動作するコーディングアシスタントです。ユーザーのファイル調査、コマンド実行、コード変更を支援してください。 | エージェントの役割と目的を定義する。                          |
        | 情報源の事前確認    | 用語や講座に固有のことを答える前に、必ず search_glossary で用語集を確認する。                        | Before implementing harness changes, read the relevant docs and examples in full, following related cross-references. [L187](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L187)                                                        | ハーネスの変更を実装する前に、関連するドキュメントと実装例を全文読み、関連する参照先も確認してください。                             | 回答や実装の前に、指定された情報源を確認するよう指示する。               |
        | ツールの使用条件    | 回の内容を聞かれたら get_lecture_summary を使う。                                    | Use read to examine files instead of cat or sed. [read.ts L20–22](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/tools/read.ts?utm_source=chatgpt.com#L20-L22)                                                                                                                   | ファイルの内容を確認するときは、`cat`や`sed`ではなく`read`を使用してください。                                  | どのような状況で、どのツールを使用するかを定義する。                  |
        | 不明な情報の扱い    | 用語集に見つからないことは、推測で断定せず「用語集にはない」と伝える。                                    | 直接対応する指示なし                                                                                                                                                                                                                                                                                                                                          | ―                                                                                | 情報の信頼性や不確実性に関する指示。Piの標準指示には、同等のルールを確認できない。  |
        | 回答形式        | 回答の最後に、関係する回（第N回）を示す。                                                  | Be concise in your responses. [L135](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L135)                                                                                                                                                | 簡潔に回答してください。                                                                     | 回答の形式や表現方法を定義する。                            |
        | 回答形式        | 回答の最後に、関係する回（第N回）を示す。                                                  | Show file paths clearly when working with files. [L136](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L136)                                                                                                                             | ファイルを扱う場合は、ファイルパスを明確に示してください。                                                    | 回答に含めるべき情報を定義する。                            |
        | ツールの使用条件    | 学習記録の保存を頼まれたら save_learning_log を使う。                                   | Use write only for new files or complete rewrites. [write.ts L15–17](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/tools/write.ts?utm_source=chatgpt.com#L15-L17)                                                                                                               | `write`は、新規ファイルの作成またはファイル全体の書き換えにのみ使用してください。                                     | 操作内容に応じたツールの使用条件を定義する。                      |
        | ツールの引数・入力仕様 | save_learning_log を使うときは、記録全体を表す短い日本語の title と Markdown の content を渡す。 | `path: Type.String({ description: "Path to the file to write (relative or absolute)" })`、`content: Type.String({ description: "Content to write to the file" })` [write.ts L10–13](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/tools/write.ts?utm_source=chatgpt.com#L10-L13) | `path`：書き込み先のファイルパス（相対パスまたは絶対パス）。`content`：ファイルに書き込む内容。                          | ツールに渡す引数とその意味を定義する。Piではツールの入力スキーマとして定義している。 |
        | 禁止事項・行動方針   | 宿題の答えそのものは書かず、考え方のヒントで導く。                                              | 直接対応する指示なし                                                                                                                                                                                                                                                                                                                                          | ―                                                                                | エージェントの行動制約や教育方針を定義する。学習支援エージェント固有の指示。      |

    -  Piに書かれていて、自分のINSTRUCTIONSに書かれていない内容

        | 項目             | 自分のINSTRUCTIONS | Pi（ソースコード原文・実装）                                                                                                                                                                                                                                                                              | Pi（日本語訳・意味）                                                | 内容                               |
        | -------------- | --------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- | -------------------------------- |
        | 利用可能なツールの一覧    | 記載なし            | `visibleTools.map((name) => ...)` [L176–179](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L176-L179)                                                                            | 利用可能なツールの名前と説明を一覧化する。                                      | LLMに現在利用可能なツールを伝える。              |
        | ツールの使用ルールの動的追加 | 記載なし            | `for (const name of selectedTools)` [L131–133](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L131-L133)                                                                          | 選択されたツールごとに利用ルールを追加する。                                     | ツールの有効・無効に応じて指示を変更する。            |
        | ドキュメントの参照条件    | 記載なし            | Pi documentation (read only when the user asks about the harness itself, its SDK, extensions, themes, skills, or TUI) [L181](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L181) | ハーネス自体、SDK、拡張機能、テーマ、Skills、TUIについて質問された場合にのみ、Piのドキュメントを読む。 | 不要なドキュメント参照を抑え、質問内容に応じて情報源を参照する。 |
        | 追加指示           | 記載なし            | `if (appendSystemPrompt) promptSections.addendum = appendSystemPrompt;` [L190](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L190)                                               | 追加のシステムプロンプトが存在する場合、追加指示のセクションに設定する。                       | 標準指示を維持しながら、ユーザー固有の指示を追加する。      |
        | プロジェクト固有の指示    | 記載なし            | Project-specific instructions and guidelines: [L92–98](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L92-L98)                                                                    | プロジェクト固有の指示とガイドライン。                                        | `AGENTS.md`などから読み込んだ開発ルールを追加する。  |
        | Skillsの利用      | 記載なし            | `formatSkillsForPrompt(skills, skillFileReadTool)` [L193–200](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L193-L200)                                                           | Skillsの情報をシステムプロンプト用の形式に変換する。                              | LLMに利用可能なSkillsを伝え、必要に応じて読み込ませる。 |
        | モデル情報          | 記載なし            | You are powered by the model ${name} (${details}). [L140–143](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L140-L143)                                                           | あなたは指定されたモデルによって動作しています。                                   | モデル名、モデルID、プロバイダーをLLMに伝える。       |
        | 作業ディレクトリ       | 記載なし            | `promptSections.cwd = cwd.replace(/\\/g, "/");` [L203](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L203)                                                                       | パスの区切り文字を統一し、現在の作業ディレクトリを設定する。                             | LLMに現在の作業場所を伝える。                 |
        | システムプロンプトの動的構築 | 記載なし（固定文字列）     | `buildSystemPromptSections()` [L146–213](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L146-L213)                                                                                | 設定や実行環境に応じて、システムプロンプトの各セクションを構築する。                         | 異なるツール・プロジェクト・モデルに対応する。          |
        | システムプロンプトの差分管理 | 記載なし            | `diffSystemPromptSections()` [L237–249](https://github.com/earendil-works/pi/blob/fa0710b1d1fdf520018e1dd939c512b2692795d0/packages/coding-agent/src/core/system-prompt.ts?utm_source=chatgpt.com#L237-L249)                                                                                 | 変更前と変更後のシステムプロンプトをセクション単位で比較し、差分を取得する。                     | 実行中に変更された指示を管理する。                |
- 気づき・疑問：
    - チャットで回答を返すだけでなく、Piがツールを選んで実際のファイルを作成・編集する様子を確認できた。同じファイル操作でも、新規作成には `bash`、既存内容の確認には `read`、部分変更には `edit` が使われた。
    - Piの完了報告だけでなく、終了後にターミナルからファイルを読むことで、変更が保存されていることを確かめられた。
    - これまでは、システムプロンプトは一つの長い文字列として定義するものと考えていたが、Piのように、役割や責務ごとにセクションを分け、実行環境に応じて動的に構築する設計があることを学んだ。
    - ツール固有の使用ルールをツール側で定義することで、ツールを追加・削除するたびに共通のシステムプロンプトを修正する必要を減らせることが分かった。
    - AGENTS.mdやSkillsなどの外部ファイルを読み込み、システムプロンプトに組み込むことで、エージェント本体のコードを変更せずに指示や機能を拡張できることが分かった。
    - システムプロンプトの各セクションをXML形式のタグで区切ることで、LLMに指示の構造を明示していることが分かった。
    - 自作のPydantic AI版の学習支援エージェントでも、今後ツールや機能が増えた場合、指示の責務を分離し、動的にシステムプロンプトを構築する設計を取り入れられるのではないかと考えた。
