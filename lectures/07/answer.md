# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
     - 厳密には、`terraform plan -out=day7.tfplan`の実行結果で、plan の最終行は以下だった。自分の AWS アカウント ID 等は伏字にしている。
        ```
        Changes to Outputs:
        + api_gateway_url            = (known after apply)
        + aws_account_id             = "xxxxxxxxx" 
        + aws_region                 = "us-east-1"
        + chat_api_endpoint          = (known after apply)
        + chat_lambda_function_name  = "simplechat-chat"
        + cloudfront_distribution_id = (known after apply)
        + cloudfront_url             = (known after apply)
        + model_id                   = "us.amazon.nova-lite-v1:0"
        + user_pool_client_id        = (known after apply)
        + user_pool_id               = (known after apply)
        + website_bucket_name        = (known after apply)

        ──────────────────────────────────────────────────────────────────────────────────────────

        Saved the plan to: day7.tfplan

        To perform exactly these actions, run the following command to apply:
        terraform apply "day7.tfplan"
        Releasing state lock. This may take a few moments...
        ```
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：
  ```text
    # aws_lambda_function.chat will be created
    + resource "aws_lambda_function" "chat" {
        + architectures                  = (known after apply)
        + arn                            = (known after apply)
        + code_sha256                    = (known after apply)
        + filename                       = "./.build/chat_lambda.zip"
        + function_name                  = "simplechat-chat"
        + handler                        = "index.lambda_handler"
        + id                             = (known after apply)
        + invoke_arn                     = (known after apply)
        + last_modified                  = (known after apply)
        + memory_size                    = 128
        + package_type                   = "Zip"
        + publish                        = false
        + qualified_arn                  = (known after apply)
        + qualified_invoke_arn           = (known after apply)
        + region                         = "us-east-1"
        + reserved_concurrent_executions = -1
        + response_streaming_invoke_arn  = (known after apply)
        + role                           = (known after apply)
        + runtime                        = "python3.14"
        + signing_job_arn                = (known after apply)
        + signing_profile_version_arn    = (known after apply)
        + skip_destroy                   = false
        + source_code_hash               = "dmijghqu5TmwZNEG6/VlaFZspVyTW4AKMKVdpskkHcQ="
        + source_code_size               = (known after apply)
        + tags_all                       = {
            + "Environment" = "Dev"
            + "ManagedBy"   = "Terraform"
            + "Project"     = "simplechat"
          }
        + timeout                        = 30
        + version                        = (known after apply)

        + environment {
            + variables = {
                + "MODEL_ID" = "us.amazon.nova-lite-v1:0"
              }
          }

        + ephemeral_storage (known after apply)

        + logging_config (known after apply)

        + tracing_config (known after apply)
      }
  ```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
     - 厳密には、apply の最後の行は以下となった。自分の AWS アカウント ID やURL等は伏字にしている。
      ```
      Apply complete! Resources: 36 added, 0 changed, 0 destroyed.

      Outputs:

      api_gateway_url = "https://xxxxxxxxxxxxx.execute-api.us-east-1.amazonaws.com/prod/"
      aws_account_id = "xxxxxxxxxxxxxx"
      aws_region = "us-east-1"
      chat_api_endpoint = "https://xxxxxxxxxxxxx.execute-api.us-east-1.amazonaws.com/prod/chat"
      chat_lambda_function_name = "simplechat-chat"
      cloudfront_distribution_id = "E6KIHRA4MXYXS"
      cloudfront_url = "https://xxxxxxxxxxxxxx.cloudfront.net"
      model_id = "us.amazon.nova-lite-v1:0"
      user_pool_client_id = "xxxxxxxxxxxxxxxxxxxxxxxxxx"
      user_pool_id = "us-east-1_FvdfJ1ez1"
      website_bucket_name = "simplechat-web-xxxxxxxxxxxxxxxxxxxxxxxxxx"
      ```
- STEP 4 の `cloudfront_distribution_id`：`E6KIHRA4MXYXS`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/2 401` 
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：
  ```text
  (aie2026-exercises) vscode ➜ /workspaces/aie-exercises-2026/simplechat/terraform (lec07) $ aws logs tail "/aws/lambda/$(terraform output -raw chat_lambda_function_name)" --since 10m \
    --filter-pattern '?"Using model" ?"Bedrock response" ?REPORT'
  2026-12-02T13:13:17.864000+00:00 2026/12/02/[$LATEST]a3af5575d1c64777a1656a80d3dc511c Using model: us.amazon.nova-lite-v1:0
  2026-12-02T13:13:20.838000+00:00 2026/12/02/[$LATEST]a3af5575d1c64777a1656a80d3dc511c Bedrock response: {"output": {"message": {"content": [{"text": "「Bedrock」は英語で「基盤」や「底岩」を意味する言葉です。具体的な意味合いは以下の通りです：\n\n1. **地質学**:\n   - **底岩**：地表の下に存在する固い岩盤のことを指します。これは土壌や堆積物の下にあり、地球の固体地殻の一部です。\n\n2. **転じて**:\n   - **基盤**：何かの根本的な基礎や土台を意味することもあります。例えば、ビジネスやプロジェクトにおいて、基盤となる重要な部分や、考え方の根底にある原則などを指します。\n\n3. **ソフトウェア**:\n   - **Microsoft Bedrock**：マイクロソフトの開発プラットフォームの一つで、主にエンタープライズアプリケーションの開発に使用されます。\n\n4. **ゲーム**:\n   - **Minecraft Bedrock Edition**：モジュラーブロックを使って様々な世界を作り上げるサンドボックスゲーム「Minecraft」のベッドロック版です。これは異なるプラットフォームでのクロスプレイをサポートするバージョンです。\n\nこれらの用途は、Bedrockが固体で安定した基盤を意味するという共通点を持っています。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 3, "outputTokens": 261, "totalTokens": 264, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
  2026-12-02T13:13:20.845000+00:00 2026/12/02/[$LATEST]a3af5575d1c64777a1656a80d3dc511c REPORT RequestId: 2f9ecc7a-4394-478b-8798-fe1d6d4869b7       Duration: 4841.37 ms    Billed Duration: 5197 ms   Memory Size: 128 MB     Max Memory Used: 90 MB  Init Duration: 354.96 ms
  2026-12-02T13:13:36.970000+00:00 2026/12/02/[$LATEST]a3af5575d1c64777a1656a80d3dc511c Using model: us.amazon.nova-lite-v1:0
  2026-12-02T13:13:40.052000+00:00 2026/12/02/[$LATEST]a3af5575d1c64777a1656a80d3dc511c Bedrock response: {"output": {"message": {"content": [{"text": "AWS Bedrockは、Amazon Web Services (AWS) が提供する人工知能（AI）および機械学習（ML）サービスの一つです。具体的には、Bedrockは開発者がAI/MLモデルを構築、テスト、デプロイするためのプラットフォームを提供します。以下にAWS Bedrockの主要な特徴と機能を紹介します：\n\n1. **カスタムモデルの構築とデプロイ**：\n   - Bedrockは、開発者が独自のデータセットを使用してカスタムAIモデルを構築することをサポートします。これにより、特定の業界やアプリケーションに合わせてAIモデルをカスタマイズすることができます。\n\n2. **既存のAIモデルの利用**：\n   - Bedrockは、Amazonが提供する様々なAIモデルにアクセスできるようにします。これにより、開発者はすぐに利用可能な高度なAI機能を活用することができます。\n\n3. **スケーラビリティと柔軟性**：\n   - Bedrockは、様々なワークロードに対応できるよう設計されており、小規模なプロジェクトから大規模なエンタープライズアプリケーションまで、柔軟に対応します。\n\n4. **セキュリティとコンプライアンス**：\n   - AWSのセキュリティ基盤を利用しており、データの保護やコンプライアンス要件を満たすための機能が提供されます。\n\n5. **統合性**：\n   - Bedrockは、AWSの他のサービス（例：S3、Lambda、SageMakerなど）と統合され、開発者がより効率的にAIアプリケーションを構築できるようにします。\n\n6. **低コスト**：\n   - Bedrockは、従量課金制であり、使用するリソースに応じてコストがかかるため、開発者は必要なリソースのみを支払うことができます。\n\nAWS Bedrockは、開発者が効率的にAIモデルを作成し、それらをアプリケーションに統合するためのプラットフォームを提供し、AI技術の活用を促進することを目的としています。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 273, "outputTokens": 418, "totalTokens": 691, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
  2026-12-02T13:13:40.064000+00:00 2026/12/02/[$LATEST]a3af5575d1c64777a1656a80d3dc511c REPORT RequestId: ab2b9859-61a4-4f60-9030-054851291fe1       Duration: 3094.61 ms    Billed Duration: 3095 ms   Memory Size: 128 MB     Max Memory Used: 90 MB
  ```

- 気づき・疑問：
  - 招待メールが届かなかった。原因は、`terraform.tfvars` の `allowed_emails` に書いた自分のメールアドレスの打ち間違いだった。
    - `terraform state list` には `aws_cognito_user.allowed[0]` があった。一方、正しいアドレスを指定して招待メールを送り直すと、`UserNotFoundException`（その利用者はいない）のエラーになった。
    - `aws cognito-idp list-users` の状態は `FORCE_CHANGE_PASSWORD`（仮パスワードを発行したが、初回ログインがまだ）だった。
    - 自分のアドレスと登録されたアドレスを比べると、記入ミスがあったことに気づいた。`terraform.tfvars` を直し、次のコマンドでデプロイし直すと解決した。

      ```bash
      # simplechat/terraform で実行する
      # 変更の予告を作り、ファイルに保存する
      terraform plan -out=day7.tfplan
      # 保存した予告の通りに AWS へ反映する
      terraform apply day7.tfplan
      ```

    - `allowed_emails` の検査が調べるのは、メールアドレスの形・例のままでないか・重複などである。実在する自分のアドレスかどうかまでは調べないので、`plan` も `apply` も成功した。
  - AWS の操作に使う SSO のログインと、アプリの画面で使う Cognito のログインは、別のものだった。SSO にログインしていても、アプリ用の招待メールが必要である。

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：発展2（2-1・2-2）まで。発展1は 1A（Gemini API）を行い、1B（Ollama・ngrok）は行っていない。実装では、モデル変更、変更前後の比較、元の設定への復旧、差分がないことの確認、復旧後のアプリ動作確認まで実施した。
- やったこと：基礎では、デプロイしたアプリの動作・公開範囲・構成を確かめ、推論の月額を試算した。実装では、モデル設定の1か所を Nova Lite から Nova Micro に変え、plan の差分を確認してから反映し、同じ質問で前後の回答・トークン数・実行時間を比べた。最後に設定を Nova Lite に戻し、AWS 上の値と `No changes.` を確認した。発展1A では、Lambda の呼び出し先を Gemini API に変え、API キーを Secrets Manager から渡して動かし、`git revert` と Terraform で Bedrock の構成に戻した。発展2 では、Lambda の版とエイリアス `live` を Terraform で作り、2-1 で新版（Nova Micro）へ約10%を流して判断し、切り替え・切り戻し・Terraform を通さない変更のずれの解消を自分で行った。2-2 では、同じ流れ（新版は `maxTokens` を16にしたもの）を Claude Code に行わせ、①〜③の報告を自分で確かめて承認し、Green が回答の途中で切れるので切り戻した。
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
  - 動作：ログインして2回質問し、ログで次のことを確かめた。
    - モデルは、2回とも `us.amazon.nova-lite-v1:0` だった。根拠は次のとおり。
      - 実行結果：ログの `Using model:` が、2回とも `us.amazon.nova-lite-v1:0` だった。
      - 設定：`terraform.tfvars` の `model_id` に書いた値が、`lambda.tf` で Lambda の環境変数（プログラムに渡す設定値）`MODEL_ID` になる。`index.py` は、その値をログに出し、Bedrock を呼ぶときの `modelId` にも使う。

      | 回 | 時刻（日本時間） | 入力トークン | 出力トークン | 実行時間 |
      |---|---|---:|---:|---:|
      | 1回目 | 2026-12-02 22:13:17 | 3 | 261 | 4841.37 ms |
      | 2回目 | 2026-12-02 22:13:36 | 273 | 418 | 3094.61 ms |

    - トークンは、AI が文章を扱うときの細かい単位である。時刻は、ログの `Using model` の行の時刻（UTC：世界の基準時刻）に9時間を足した。
    - 2回目の入力が増えたのは、このアプリが前の質問と回答も一緒に送るためと考えられる。
  - 公開範囲：
    - 画面の URL は、知っている人なら誰でも開ける（CloudFront の設定から）。
    - API（プログラムを呼び出す窓口）の `POST /chat` は、Cognito（ログインを担当するサービス）でログインした人だけが使える。ログインせずに呼ぶと `401`（認証エラー）になった。
    - サインアップ（自分での利用者登録）は、誰もできない。`allow_admin_create_user_only = true`（管理者だけが利用者を作れる）にしているためである。
    - ログインできるのは、`allowed_emails` に書いたアドレスから作られた利用者だけである。
    - ログインしないと、アプリから AI に質問できない。
  - 構成：`terraform state list` で確かめた。`data.` の行（Terraform が参照・計算した情報）を除くと36個で、apply の `36 added` と一致した。

    | 役割 | AWS のサービス | 主なリソース（AWS に作った部品） |
    |---|---|---|
    | 画面の配信（CDN） | Amazon CloudFront | `aws_cloudfront_distribution.website` |
    | 画面ファイルの保存 | Amazon S3 | `aws_s3_bucket.website`（置き場）、`aws_s3_object.index_html` など（ファイル） |
    | 利用者の認証 | Amazon Cognito | `aws_cognito_user_pool.chatbot`（利用者の名簿）、`aws_cognito_user.allowed[0]`（利用者） |
    | API の入口 | Amazon API Gateway | `aws_api_gateway_rest_api.chatbot`（入口）、`aws_api_gateway_authorizer.cognito`（ログインの確認） |
    | アプリの処理 | AWS Lambda | `aws_lambda_function.chat` |
    | 回答の生成 | Amazon Bedrock | モデルは AWS が用意するため一覧にない。呼ぶ許可は `aws_iam_role_policy.chat_lambda_bedrock` |
    | ログ | Amazon CloudWatch Logs | `aws_cloudwatch_log_group.chat_lambda` |

    - 画面は CloudFront が S3 のファイルを届ける。質問は、画面から API Gateway、Lambda、Bedrock の順に渡る。
    - state（Terraform が作った物の記録）用の S3 バケットは、スクリプトで作ったため一覧にない。
    
  - 月額試算：推論（AI が回答を作る処理）は、月に約 1.80 ドル。
    - 質問数の仮定：100人 × 1日10回 × 20日 = 20,000回。
    - トークン数の仮定：上の2回の平均を使い、1回あたり入力138、出力339.5とした。
    - 単価：Nova Lite は、100万トークンあたり入力0.06ドル、出力0.24ドル（地理的な地域間推論〔アメリカなど、同じ地理的範囲の複数の地域のどこかで処理する方法〕・スタンダードティア〔ティアは、処理の優先度などで分けたサービスと料金の区分〕、`us-east-1`）。[Amazon Bedrock の料金ページ](https://aws.amazon.com/bedrock/pricing/)（2026-12-03 参照）で確かめ、[AWS の価格データ](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrock/current/us-east-1/index.json)（2026-12-01 発行）とも一致した。
    - この単価を選んだ根拠：AWS 公式の [Nova Lite のページ](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-lite.html)（2026-12-03 参照）に、`us.amazon.nova-lite-v1:0` は US の Geo inference ID（地理的な地域間推論で使う名前）とある。`us-east-1` から呼ぶと、バージニア北部・オハイオ・オレゴンのどこかで処理される。
    - 計算：

      ```text
      入力：20,000 × 138   ÷ 1,000,000 × 0.06 = 0.1656 ドル
      出力：20,000 × 339.5 ÷ 1,000,000 × 0.24 = 1.6296 ドル
      合計：0.1656 + 1.6296 = 1.7952 ドル
      ```

    - 全部が2回目と同じ量（入力273、出力418）なら、約 2.33 ドルになる。会話が長くなると、入力の料金が増えやすい。
    - 2回だけの測定なので、実際の平均とは違う可能性がある。
    - Lambda・API Gateway・CloudFront・S3・CloudWatch Logs などの料金と、無料利用枠は含めていない。

- AI ツールを使った箇所と、自分で確かめた範囲：
  - AI（Claude Code）：用語と構成の説明、コードの設定の確認、価格データの取得と計算、この基礎の記録の文案に使った。
  - AI（Codex）：実装の手順書の整理、課題文との照合、plan とログの読み取り、初期化時間と実行時間の説明、実装の記録の文案に使った。
  - 自分：画面での質問、ログ、ログイン前の `401`、`terraform state list` の結果、料金ページの Nova Lite の単価を確かめた。
  - 自分（実装）：ターミナルでモデルの単体呼び出しと Terraform の操作を行い、変更前後のアプリの回答とログを確認した。変更後の `MODEL_ID` は AWS CLI と Lambda コンソールの両方で確認した。復旧後は AWS CLI で Nova Lite の値を読み、`terraform plan` の `No changes.` を確認し、アプリの動作も確認した。
  - AI（Claude Code、発展1A）：手順書の作成、API の仕様と失敗の原因の説明、記録の文案に使った。
  - 自分（発展1A）：API キーの作成と Secrets Manager への登録、curl での確認、`terraform plan`・`apply`、ログとアプリの回答の確認、`git revert` での戻しを行った。
  - AI（Claude Code、発展2 の手順と記録）：手順書の作成と更新、貼った出力の読み取りと説明、answer.md の発展2の記録の文案に使った。
  - AI（Claude Code、発展2 の 2-2 の作業者）：別の開発コンテナで、`index.py` の変更、plan の保存、承認後の apply、`live` の呼び出しとログの集計、報告を行わせた。`terraform.tfvars` は AI に読ませず、変える値を報告させた。
  - 自分（発展2）：2-1 のコマンドとコンソールの確認はすべて自分で行った。2-2 では、AI が実行するコマンドを1つずつ読んで許可し、`terraform.tfvars` を書き換え、AI とは別のターミナルで plan を読み、保存された記録とログから件数と `stopReason` を数え直し、画面から質問して版をログで確かめてから、①〜③を承認した。2-2 の後の `index.py` の戻しと再公開も自分で行った。

- 気づき・疑問：
  - 1日目に演習のデプロイを実施して、次の日続きから実施しようとしたら、開発コンテナ内から、terraform state list でエラーが発生。認証情報がないと出た。原因は、SSO のログインが切れていたことだった。再ログインして解決した。
  - 地域間推論（複数の地域のどこかで AI の処理をする仕組み）を使っていると判断した根拠は、次の3つである。
    1. ログの `Using model:` は、`us.amazon.nova-lite-v1:0` だった。
    2. `simplechat/lambda/index.py` は、ログに出した値と同じ `MODEL_ID` を、`modelId=MODEL_ID` として Bedrock に渡している。
    3. AWS 公式の [Nova Lite のページ](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-lite.html)では、この名前は US の `Geo inference ID`（地理的な地域間推論で使う名前）である。
  - `us.` という先頭の文字だけでは、根拠として足りない。AWS 公式の[推論プロファイル（どのモデルをどの地域で処理するかを決めた設定）の説明](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-support.html)は、先頭の文字だけで処理する場所を判断しないよう注意している。
  - Nova Lite と Nova 2 Lite は別のモデルだった。Nova 2 Lite のグローバルの単価で計算すると月に約17.80ドルになり、正しい試算の約10倍になる。モデル名と、表の見出しの両方を確かめる必要がある。
  - 今回の試算では、料金の約9割が出力だった。出力の単価が入力の4倍で、平均のトークン数も出力の方が多かったためである。
  - 疑問：2回の質問は、バージニア北部・オハイオ・オレゴンのどこで処理されたのか。今回のログでは分からない。

### 実装 の記録

- 変更したところと理由：
  - `simplechat/terraform/terraform.tfvars` の `model_id` だけを、`us.amazon.nova-lite-v1:0` から `us.amazon.nova-micro-v1:0` に変えた。生成の設定や画面のコードは、この比較のためには変更していない。
  - モデルを変えると、同じ質問に対する回答・トークン数・実行時間・推論料金がどう変わるかを確かめるため、Nova Micro を選んだ。
  - 権限と API の形式：先に AWS CLI の `converse` で Nova Micro の単体呼び出しに成功した。ただし、この操作の認証情報はターミナルのもので、アプリの Lambda が使う認証情報とは別である。アプリは `index.py` の `invoke_bedrock(...)` から `invoke_model` を呼び、`messages` と `inferenceConfig` を含む JSON を渡している。アプリのリクエスト形式を変更せず、Nova Micro の回答と使用トークン数を2回とも取得できたので、今回アプリが使った認証経路と既存形式で動作することを確認した。実行ロールと共有ロールのどちらで Bedrock を呼んだかは、絞り込んだログだけでは特定していない。
- plan の差分（最後の行と、変わるリソース）：
  - `terraform plan -out=day7.tfplan` で変更計画を保存し、`terraform show -no-color day7.tfplan | sed ...` のマスキング後の表示で差分を確認した。
  - 件数は `Plan: 0 to add, 1 to change, 0 to destroy.`。更新対象は `aws_lambda_function.chat` の環境変数 `MODEL_ID` だけで、`~`（update in-place）だった。作成・削除・置き換えはなかった。

  ```text
  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
        tags                           = {}
        # (32 unchanged attributes hidden)

      ~ environment {
          ~ variables = {
              ~ "MODEL_ID"                = "us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"
                # (1 unchanged element hidden)
            }
        }

        # (3 unchanged blocks hidden)
    }

  Plan: 0 to add, 1 to change, 0 to destroy.

  Changes to Outputs:
    ~ model_id                   = "us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"
  ```

  - `Changes to Outputs` は Terraform の出力値の変更で、追加のリソース変更ではない。反映後、AWS CLI の `get-function-configuration` と Lambda コンソールの環境変数一覧の両方で、`MODEL_ID` が `us.amazon.nova-micro-v1:0` になっていることを確認した。
- 変更の前後の結果（同じ質問での違い）：
  - 質問：「Terraformのplanとapplyの違いを、AWSの設定が変わるタイミングに触れて2文で説明してください。」。変更前後に各2回、新しい会話で質問した。
  - ログの `Using model:` は、変更前が `us.amazon.nova-lite-v1:0`、変更後が `us.amazon.nova-micro-v1:0` だった。変更後のターミナルとコンソールのログは、時刻と `RequestId` が一致する同じ2回分なので、重複して数えていない。

  | 回 | モデル | 入力トークン | 出力トークン | `Duration` | `Init Duration` |
  |---|---|---:|---:|---:|---|
  | 変更前1 | Nova Lite | 26 | 68 | 2698.43 ms | 353.81 ms |
  | 変更前2 | Nova Lite | 26 | 78 | 1161.86 ms | ログに表示なし |
  | 変更後1 | Nova Micro | 28 | 83 | 2657.89 ms | 379.12 ms |
  | 変更後2 | Nova Micro | 26 | 81 | 645.60 ms | ログに表示なし |

  - 回答全文：
    - 変更前1：`terraform plan`は、指定したインフラ設定の変更をシミュレートし、変更点を表示するコマンドであり、実際の変更は行われません。`terraform apply`は、`plan`で確認した変更を実行して、AWSの設定を更新するコマンドです。
    - 変更前2：Terraformの`plan`コマンドは、設定変更の概要を表示するだけで実行環境には変更を加えず、`apply`コマンドは計画に基づいてAWSリソースを変更します。変更を実際に適用する前に計画を確認したい場合や、変更の内容を事前に把握したい場合には`plan`コマンドを使用します。
    - 変更後1：Terraformの`plan`は、設定変更をシミュレートして、どのような変更が起こるかを事前に確認します。一方、`apply`は`plan`で示された変更を実行し、AWSリソースを実際の状態に反映させます。つまり、`plan`は変更の予測を示し、`apply`は設定を実際に変更します。
    - 変更後2：Terraformの`plan`は、設定ファイルに基づいて変更を実施する予定をシミュレーションし、変更内容と影響を予め確認します。一方、`apply`は`plan`で示された変更を実際にAWSに適用し、設定を変更します。つまり、`plan`は変更をプレビューし、`apply`は設定を変更します。
  - 速さ：初期化時間の表示がない2回目同士で比べると、`Duration` は 1161.86 ms → 645.60 ms だった。今回は Nova Micro の方が短かったが、各1件の比較なので、一般的な性能差とは断定しない。これは Bedrock だけの推論時間ではなく、Lambda の関数全体の実行時間である。
  - 初期化：`Init Duration` は関数の処理を始める前の準備時間で、`Duration` とは別に記録した。初期化が発生した1回目と、準備済みの2回目を分けて比べた。
  - 回答：どちらも「plan は変更内容の確認、apply は実際の反映」という違いを説明した。ただし、Nova Lite は2回とも2文、Nova Micro は2回とも3文で、Micro は「2文で」という指定に従わなかった。
  - トークン数：2回目同士では入力がともに26、出力が78 → 81だった。変更後1回目だけ入力が28だった理由は、入力間違いで送ってしまったため。
  - 料金：既存の基礎記録と実装手順書で用いた単価（100万トークンあたり、Nova Lite は入力0.06ドル・出力0.24ドル、Nova Micro は入力0.035ドル・出力0.14ドル）を前提に、2回目の実測トークン数で推論料金を計算すると、次のようになる。今回この記録を作成する際に単価を再取得したものではなく、実際の請求額でもない。

    ```text
    Nova Lite ：(26 × 0.06  + 78 × 0.24) ÷ 1,000,000 = 0.00002028 ドル
    Nova Micro：(26 × 0.035 + 81 × 0.14) ÷ 1,000,000 = 0.00001225 ドル
    ```

    - 今回の2回目の回答では、Micro は出力が少し長かったが、上の単価を前提とする推論料金は低くなった。Lambda・API Gateway・CloudFront・S3・CloudWatch Logs などの料金と、無料利用枠は含めていない。
- 戻し方と、戻した結果：
  - `terraform.tfvars` は Git の管理外なので、`git restore` ではなく、`model_id` を `us.amazon.nova-lite-v1:0` に書き戻した。`grep -n '^model_id' terraform.tfvars` の出力は `23:model_id = "us.amazon.nova-lite-v1:0"` だった。
  - 戻す変更も `terraform plan -out=day7.tfplan` で計画を作り、差分を確認した。件数は `Plan: 0 to add, 1 to change, 0 to destroy.` で、`aws_lambda_function.chat` の `MODEL_ID` が Micro → Lite に戻る変更だけだった。

    ```text
    ~ "MODEL_ID" = "us.amazon.nova-micro-v1:0" -> "us.amazon.nova-lite-v1:0"
    Plan: 0 to add, 1 to change, 0 to destroy.
    ```

  - 保存した変更計画を適用するコマンドは `terraform apply day7.tfplan`。apply の完了メッセージ自体は、この記録には残していない。復旧後の AWS の設定と plan は、次の結果を確認した。

    ```text
    # aws lambda get-function-configuration で確認した MODEL_ID
    us.amazon.nova-lite-v1:0

    # 復旧後の terraform plan
    No changes. Your infrastructure matches the configuration.
    ```

  - Lambda の設定が Nova Lite に戻り、Terraform の構成と AWS の実物に差分がないことを確認した。復旧後のアプリ動作確認も実施した。

### 発展1A の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：Google の Gemini API（`generativelanguage.googleapis.com`）、モデルは `gemini-3.5-flash-lite`（応答の `modelVersion` も `gemini-3.5-flash-lite`）。
- API の仕様（認証・リクエストとレスポンスの形）：
  - 開発コンテナから curl で 1 回送り、`HTTP 200` で回答が返った。

    ```bash
    curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent" \
        -H "x-goog-api-key: $GEMINI_API_KEY" \
        -H "Content-Type: application/json" \
        -d '{"contents":[{"role":"user","parts":[{"text":"桃太郎の話を3行で教えて"}]}]}'
    ```

    ```json
    {
      "candidates": [
        {
          "content": {
            "parts": [
              {
                "text": "おばあさんが川から拾った桃から生まれた桃太郎が、…（3 行の回答）",
                "thoughtSignature": "EqQBCqEB…（省略）"
              }
            ],
            "role": "model"
          },
          "finishReason": "STOP",
          "index": 0
        }
      ],
      "usageMetadata": {
        "promptTokenCount": 9,
        "candidatesTokenCount": 82,
        "totalTokenCount": 91,
        "promptTokensDetails": [{ "modality": "TEXT", "tokenCount": 9 }],
        "serviceTier": "standard"
      },
      "modelVersion": "gemini-3.5-flash-lite",
      "responseId": "…（省略）"
    }
    ```

  - 接続：`POST https://generativelanguage.googleapis.com/v1beta/models/<モデル名>:generateContent`。モデル名は URL のパスに入る（Bedrock は `modelId` の引数）。
  - 認証：ヘッダー `x-goog-api-key` に API キーを入れる（Bedrock は Lambda の実行ロールの IAM の権限）。
  - リクエスト：会話は `contents` の配列、1 つの発言は `{"role": "user", "parts": [{"text": ...}]}`。Bedrock の `messages`・`content` にあたる。
  - レスポンス：回答の文章は `candidates[0].content.parts[0].text`、回答した側の役割は `model`（Bedrock は `assistant`）。止まった理由は `finishReason`（`STOP` は最後まで答えたこと）。トークン数は `usageMetadata`（入力 9・出力 82・合計 91）。
  - `thoughtSignature`（思考の署名）は、モデルの内部の推論を暗号化したもの（[Google AI Studio のドキュメント「Thought signatures」](https://aistudio.google.com/docs/thought-signatures)。Google の公式ドキュメント）。課題文の表には無い項目で、回答の文章ではないので、Lambda では読まない。
  - コードの差分（`git diff simplechat/`）。`index.py` に、Secrets Manager からキーを読む `get_gemini_api_key` と、Gemini を呼ぶ `invoke_gemini` を足し、`lambda_handler` の Bedrock を呼ぶ部分を `invoke_gemini` の呼び出しに差し替えた。`lambda.tf` と `variables.tf` には、シークレットを読む権限と ARN を渡す設定を足した。plan には `source_code_hash` が変わったことしか出ないので、何を変えたかをここに残す。キー・アカウント ID は含まれていない。

    ```diff
    diff --git a/simplechat/lambda/index.py b/simplechat/lambda/index.py
    index c8cc79a..4a5a668 100644
    --- a/simplechat/lambda/index.py
    +++ b/simplechat/lambda/index.py
    @@ -3,6 +3,10 @@ import json
     import os
     import boto3
     import re  # 正規表現モジュールをインポート
    +# HTTP の失敗（400 など）を受け取る
    +import urllib.error
    +# HTTP の要求を送る
    +import urllib.request
     from datetime import datetime, timedelta, timezone
     from botocore.config import Config
     from botocore.exceptions import ClientError
    @@ -84,6 +88,105 @@ def invoke_bedrock(**kwargs):
                 use_shared_bedrock = True
         return get_shared_bedrock_client().invoke_model(**kwargs)
     
    +
    +# Gemini API の URL（{model} にモデル名が入る）
    +GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    +# Secrets Manager から読んだ API キー（毎回読まないよう、Lambda が動いている間は使い回す）
    +gemini_api_key = None
    +
    +
    +def get_gemini_api_key():
    +    """
    +    Gemini の API キーの読み出し関数
    +
    +    Gemini の API キーを Secrets Manager から読み、2 回目からは読んだ値を使い回す
    +
    +    Returns:
    +        str: Gemini の API キー
    +    """
    +    global gemini_api_key
    +    # まだ読んでいない場合
    +    if gemini_api_key is None:
    +        # Lambda の実行ロールの権限で Secrets Manager のクライアントを作る
    +        secrets_client = boto3.client("secretsmanager")
    +        # 環境変数 GEMINI_API_KEY_SECRET_ARN の ARN でシークレットを読む
    +        secret = secrets_client.get_secret_value(SecretId=os.environ["GEMINI_API_KEY_SECRET_ARN"])
    +        # SecretString にキーの文字列がそのまま入っている
    +        gemini_api_key = secret["SecretString"]
    +    return gemini_api_key
    +
    +
    +def invoke_gemini(messages):
    +    """
    +    Gemini の呼び出し関数
    +
    +    会話を Gemini API の generateContent に送り、回答の文章を返す
    +
    +    Args:
    +        messages (list[dict]): role（user か assistant）と content（文字列）を持つ会話。
    +            例: [{"role": "user", "content": "桃太郎の話を3行で教えて"}]
    +
    +    Returns:
    +        str: モデルの回答の文章
    +
    +    Raises:
    +        Exception: HTTP エラー、接続できない、回答が空のとき
    +    """
    +    # 画面の形（role と content）を Gemini の形（role と parts）に変える
    +    contents = []
    +    for msg in messages:
    +        # assistant の発言の場合
    +        if msg["role"] == "assistant":
    +            # Gemini ではモデルの発言の役割を model と呼ぶ
    +            role = "model"
    +        # user の発言の場合
    +        else:
    +            role = "user"
    +        contents.append({"role": role, "parts": [{"text": msg["content"]}]})
    +
    +    # Gemini に送る JSON（生成の設定は今の Bedrock の値にそろえる）
    +    payload = {
    +        "contents": contents,
    +        "generationConfig": {"maxOutputTokens": 512, "temperature": 0.7, "topP": 0.9},
    +    }
    +    # Gemini の API キーの読み出し関数（get_gemini_api_key）を呼び出し、Secrets Manager のキーを受け取って、
    +    # POST の要求を組み立てる（API キーはヘッダーに入れ、URL には入れない）
    +    request = urllib.request.Request(
    +        GEMINI_URL.format(model=MODEL_ID),
    +        data=json.dumps(payload).encode("utf-8"),
    +        headers={"Content-Type": "application/json", "x-goog-api-key": get_gemini_api_key()},
    +        method="POST",
    +    )
    +    try:
    +        # API Gateway の 29 秒より前に諦めるよう、25 秒で打ち切って送る
    +        with urllib.request.urlopen(request, timeout=25) as response:
    +            # 応答の JSON を辞書に変える
    +            body = json.loads(response.read())
    +    # HTTP の状態コードが失敗（400・403・404・429 など）の場合
    +    except urllib.error.HTTPError as error:
    +        # 状態コードと、Gemini が返したエラーの status だけを残す（キーはログに書かない）
    +        try:
    +            status = json.loads(error.read()).get("error", {}).get("status", "")
    +        # エラーの本文が JSON でない場合
    +        except ValueError:
    +            status = ""
    +        raise Exception(f"Gemini HTTP error: {error.code} {status}") from None
    +    # 接続できない・時間切れの場合
    +    except (urllib.error.URLError, TimeoutError) as error:
    +        raise Exception(f"Gemini connection error: {error}") from None
    +
    +    # トークン数と終了の理由をログに書く（回答が空のときの手がかりにする）
    +    candidates = body.get("candidates") or [{}]
    +    print("Gemini usage:", json.dumps(body.get("usageMetadata", {})),
    +          "finishReason:", candidates[0].get("finishReason"))
    +    # 最初の候補の parts から、文章をつないで取り出す
    +    parts = candidates[0].get("content", {}).get("parts", [])
    +    content = "".join(part.get("text", "") for part in parts)
    +    # 回答が空の場合
    +    if not content:
    +        raise Exception("No response content from the model")
    +    return content
    +
     # 1 回のリクエストで受け付ける量の上限（Bedrock の料金が増えすぎないようにする）
     MAX_MESSAGE_CHARS = 4000     # 1 つのメッセージの文字数
     MAX_HISTORY_MESSAGES = 20    # モデルに送る会話の履歴の数（古いものから捨てる）
    @@ -173,52 +276,10 @@ def lambda_handler(event, context):
                 "content": message
             })
     
    -        # Nova Liteモデル用のリクエストペイロードを構築
    -        # 会話履歴を含める
    -        bedrock_messages = []
    -        for msg in messages:
    -            if msg["role"] == "user":
    -                bedrock_messages.append({
    -                    "role": "user",
    -                    "content": [{"text": msg["content"]}]
    -                })
    -            elif msg["role"] == "assistant":
    -                bedrock_messages.append({
    -                    "role": "assistant",
    -                    "content": [{"text": msg["content"]}]
    -                })
    -
    -        # invoke_model用のリクエストペイロード
    -        request_payload = {
    -            "messages": bedrock_messages,
    -            "inferenceConfig": {
    -                "maxTokens": 512,
    -                "stopSequences": [],
    -                "temperature": 0.7,
    -                "topP": 0.9
    -            }
    -        }
    -
    -        # ensure_ascii=False：日本語を \uXXXX ではなく、読める文字のままログに書く
    -        print("Calling Bedrock invoke_model API with payload:", json.dumps(request_payload, ensure_ascii=False))
    -
    -        # invoke_model APIを呼び出し（自分のアカウントで使えないときは、共有の Bedrock を使う）
    -        response = invoke_bedrock(
    -            modelId=MODEL_ID,
    -            body=json.dumps(request_payload),
    -            contentType="application/json"
    -        )
    -
    -        # レスポンスを解析
    -        response_body = json.loads(response['body'].read())
    -        print("Bedrock response:", json.dumps(response_body, default=str, ensure_ascii=False))
    -
    -        # 応答の検証
    -        if not response_body.get('output') or not response_body['output'].get('message') or not response_body['output']['message'].get('content'):
    -            raise Exception("No response content from the model")
    -
    -        # アシスタントの応答を取得
    -        assistant_response = response_body['output']['message']['content'][0]['text']
    +        # Gemini の呼び出し関数（invoke_gemini）を呼び出し、会話全体（例: [{"role": "user", "content": "桃太郎の話を3行で教えて"}]）を渡して、回答の文章を受け取る
    +        assistant_response = invoke_gemini(messages)
    +        # 回答の文字数だけをログに書く（本文やキーは書かない）
    +        print("Gemini response length:", len(assistant_response))
     
             # アシスタントの応答を会話履歴に追加
             messages.append({
    diff --git a/simplechat/terraform/lambda.tf b/simplechat/terraform/lambda.tf
    index 3d4e8a9..f733f91 100644
    --- a/simplechat/terraform/lambda.tf
    +++ b/simplechat/terraform/lambda.tf
    @@ -54,6 +54,26 @@ resource "aws_iam_role_policy" "chat_lambda_bedrock" {
       policy = data.aws_iam_policy_document.chat_lambda_bedrock.json
     }
     
    +# Secrets Manager の Gemini の API キーを名前で探す（ARN などだけを読み、キーの値は state に入らない）
    +data "aws_secretsmanager_secret" "gemini_api_key" {
    +  name = var.gemini_api_key_secret_name
    +}
    +
    +# このシークレット 1 件だけを読む権限
    +data "aws_iam_policy_document" "chat_lambda_gemini_secret" {
    +  statement {
    +    actions   = ["secretsmanager:GetSecretValue"]
    +    resources = [data.aws_secretsmanager_secret.gemini_api_key.arn]
    +  }
    +}
    +
    +# 上の権限を、Lambda の実行ロールに付ける
    +resource "aws_iam_role_policy" "chat_lambda_gemini_secret" {
    +  name   = "gemini-secret-read"
    +  role   = aws_iam_role.chat_lambda.id
    +  policy = data.aws_iam_policy_document.chat_lambda_gemini_secret.json
    +}
    +
     # ロググループを Terraform で管理し、保持期間を設定する。
     # （Lambda 任せで自動作成させると、terraform destroy 後もログが残る）
     resource "aws_cloudwatch_log_group" "chat_lambda" {
    @@ -85,12 +105,15 @@ resource "aws_lambda_function" "chat" {
         variables = {
           MODEL_ID                = var.model_id
           SHARED_BEDROCK_ROLE_ARN = var.shared_bedrock_role_arn
    +      # Gemini の API キーを入れたシークレットの ARN（キーの値そのものは渡さない）
    +      GEMINI_API_KEY_SECRET_ARN = data.aws_secretsmanager_secret.gemini_api_key.arn
         }
       }
     
       depends_on = [
         aws_iam_role_policy_attachment.chat_lambda_basic,
         aws_iam_role_policy.chat_lambda_bedrock,
    +    aws_iam_role_policy.chat_lambda_gemini_secret,
         aws_cloudwatch_log_group.chat_lambda,
       ]
     }
    diff --git a/simplechat/terraform/variables.tf b/simplechat/terraform/variables.tf
    index 5ec5715..26c96a9 100644
    --- a/simplechat/terraform/variables.tf
    +++ b/simplechat/terraform/variables.tf
    @@ -71,3 +71,10 @@ variable "log_retention_days" {
       type        = number
       default     = 7
     }
    +
    +# Gemini の API キーを入れたシークレットの名前（キーの値ではない）
    +variable "gemini_api_key_secret_name" {
    +  description = "Gemini の API キーを入れた Secrets Manager のシークレット名"
    +  type        = string
    +  default     = "simplechat/gemini-api-key"
    +}
    ```

- API キーの渡し方：
  - Google AI Studio のキーを、開発コンテナのシェルの変数に `read -rsp`（入力を画面に出さずに読む Bash の命令）で入れ、curl で使えることを確かめてから、同じ変数から AWS Secrets Manager のシークレット `simplechat/gemini-api-key`（`us-east-1`）に保存した。保存したあと、変数は `unset` で消した。キーを置き続ける場所は、Secrets Manager だけである。
  - シークレットは、前に AWS コンソールで作っていたので、`put-secret-value` で値を入れ替えた。今の版（`AWSCURRENT`）が、curl で確かめたキーになった。

    ```text
    {
        "ARN": "arn:aws:secretsmanager:us-east-1:<アカウントID>:secret:simplechat/gemini-api-key-r6DyGO",
        "Name": "simplechat/gemini-api-key",
        "VersionId": "d7696ef1-926e-4ce5-b1a7-afa9f226bde2",
        "VersionStages": [
            "AWSCURRENT"
        ]
    }
    ```

  - 自分のロールでは値を読めない（下の「観測した失敗」）。値を読むのは Lambda だけにした。`lambda.tf` で、シークレットを名前から探し（`data "aws_secretsmanager_secret"`。名前は `variables.tf` の変数 `gemini_api_key_secret_name` で渡す）、Lambda の実行ロールに、このシークレット 1 件だけを読む `secretsmanager:GetSecretValue` の権限を付けた。Lambda には、シークレットの ARN だけを環境変数 `GEMINI_API_KEY_SECRET_ARN` で渡し、キーの値は Terraform の変数・state・Git に入れていない。
  - `terraform plan` で、権限が 1 件だけ足され、環境変数には ARN だけが入り、キーの値がどこにも出ないことを確かめた（`terraform show` の出力から抜き出し、アカウント ID を伏せた）。

    ```text
      # aws_iam_role_policy.chat_lambda_gemini_secret will be created
      + resource "aws_iam_role_policy" "chat_lambda_gemini_secret" {
          + name        = "gemini-secret-read"
          + policy      = jsonencode(
                {
                  + Statement = [
                      + {
                          + Action   = "secretsmanager:GetSecretValue"
                          + Effect   = "Allow"
                          + Resource = "arn:aws:secretsmanager:us-east-1:<アカウントID>:secret:simplechat/gemini-api-key-r6DyGO"
                        },
                    ]
                  + Version   = "2012-10-17"
                }
            )
          + role        = "simplechat-chat-lambda-role"
        }

      # aws_lambda_function.chat will be updated in-place
          ~ environment {
              ~ variables = {
                  + "GEMINI_API_KEY_SECRET_ARN" = "arn:aws:secretsmanager:us-east-1:<アカウントID>:secret:simplechat/gemini-api-key-r6DyGO"
                  ~ "MODEL_ID"                  = "us.amazon.nova-lite-v1:0" -> "gemini-3.5-flash-lite"
                    # (1 unchanged element hidden)
                }
            }

    Plan: 1 to add, 1 to change, 0 to destroy.
    ```

- 観測した失敗と、その原因・修正の根拠：
  - キーのヘッダー（`x-goog-api-key`）を付けずに同じ質問を送ると、`403 PERMISSION_DENIED` が返った（手順7）。

    ```json
    {
      "error": {
        "code": 403,
        "message": "Permission denied on the service.",
        "status": "PERMISSION_DENIED",
        "details": [
          {
            "@type": "type.googleapis.com/google.rpc.ErrorInfo",
            "reason": "ACCESS_DENIED",
            "domain": "googleapis.com",
            "metadata": { "service": "generativelanguage.googleapis.com" }
          },
          {
            "@type": "type.googleapis.com/google.rpc.LocalizedMessage",
            "locale": "en-US",
            "message": "Permission denied on the service."
          }
        ]
      }
    }
    ```

    - 原因：認証の情報が無い要求なので、Gemini API がサービスの利用を拒んだ。課題文の表の「認証：ヘッダー・キー・権限 → 401、403」に当たる。
    - 401（認証されていない）ではなく 403（権限が無い）が返った。キーが間違っているときは 400 `API key not valid` になるので、状態コードで「キーが無い」と「キーが違う」を見分けられる。
    - 修正の根拠：手順6 で、同じ要求に `x-goog-api-key` を付けると `HTTP 200` で回答が返った。Lambda でも、このヘッダーにキーを入れて送る。
  - 自分のロールでは、シークレットの値を読めなかった。保存したキーを `get-secret-value` で読み出そうとしたら、`AccessDeniedException`（権限が無いために拒まれたことを表すエラー）になった。

    ```text
    aws: [ERROR]: An error occurred (AccessDeniedException) when calling the GetSecretValue operation: User: arn:aws:sts::<アカウントID>:assumed-role/AWSReservedSSO_Student_.../<メールアドレス> is not authorized to perform: secretsmanager:GetSecretValue on resource: simplechat/gemini-api-key because no identity-based policy allows the secretsmanager:GetSecretValue action
    0
    空白なし
    ```

    - 原因：講座から配られた SSO のロール（`AWSReservedSSO_Student_...`）に付いたアイデンティティベースのポリシー（ロールに付ける許可）に、`secretsmanager:GetSecretValue` の許可が無い。エラーの最後の "because no identity-based policy allows" が、このことを示している。
    - シークレットを作ることはできたので、配られたロールは「保存はできるが、値は読めない」権限になっている。
    - 変数が空のまま次の行が動いたので、文字数は `0` になった。`空白なし` は、空の値に空白が無いという意味で、キーが正しいことを表していない。
    - 対処：開発コンテナで試すときは、シークレットから読まず、キーを `read -rsp` でシェルの変数に入れて curl で使う。課題文の手順（変数のキーで curl → 同じ変数から create-secret）と同じ形である。Lambda は、手順11 で実行ロールに `GetSecretValue` の許可を付けるので、自分のロールで読めなくてもシークレットを読める。
- 動作の結果（Lambda のログなど）：
  - `terraform apply` で、権限の追加と Lambda の更新を反映した。

    ```text
    Apply complete! Resources: 1 added, 1 changed, 0 destroyed.
    ```

  - 画面から、新しい会話で続けて 2 回質問した。2 回目は「その2つ」とだけ書き、前の会話がないと答えられない質問にした。
    - 1 回目：「AWS IAMのロールに付ける信頼ポリシーと権限ポリシーの違いを、アイデンティティベースとリソースベースのどちらに当たるかに触れて2文で説明してください。」→ 信頼ポリシーはリソースベースで、ロールを誰が引き受けられるかを定める。権限ポリシーはアイデンティティベースで、ロールが何をできるかを定める、という 2 文が返った。
    - 2 回目：「その2つのうち、LambdaがSecrets Managerのシークレットを読む許可を書くのはどちらですか。ポリシーの名前だけ答えてください」→「権限ポリシー」と返った。前の会話が Gemini に届いている（`assistant` を `model` に変えて送れている）。
    - 画面には、Gemini が太字の印に使った `**` がそのまま表示された。画面が Markdown を太字に変えずに表示するためで、動作には関係しない。
  - Lambda のログ（`aws logs tail` で、モデル・使用量・回答の文字数・エラー・実行時間の行だけを表示）：

    ```text
    2026-12-12T09:03:57.864000+00:00 2026/12/12/[$LATEST]46559a6149d046f282723489ce4a2b9b Using model: gemini-3.5-flash-lite
    2026-12-12T09:03:59.294000+00:00 2026/12/12/[$LATEST]46559a6149d046f282723489ce4a2b9b Gemini usage: {"promptTokenCount": 40, "candidatesTokenCount": 75, "totalTokenCount": 115, "promptTokensDetails": [{"modality": "TEXT", "tokenCount": 40}], "serviceTier": "standard"} finishReason: STOP
    2026-12-12T09:03:59.294000+00:00 2026/12/12/[$LATEST]46559a6149d046f282723489ce4a2b9b Gemini response length: 155
    2026-12-12T09:03:59.296000+00:00 2026/12/12/[$LATEST]46559a6149d046f282723489ce4a2b9b REPORT RequestId: f7578aca-b8f6-4b53-9909-31f567031dd2  Duration: 3216.10 ms    Billed Duration: 3589 ms      Memory Size: 128 MB     Max Memory Used: 92 MB  Init Duration: 372.83 ms
    2026-12-12T09:04:20.455000+00:00 2026/12/12/[$LATEST]46559a6149d046f282723489ce4a2b9b Using model: gemini-3.5-flash-lite
    2026-12-12T09:04:20.852000+00:00 2026/12/12/[$LATEST]46559a6149d046f282723489ce4a2b9b Gemini usage: {"promptTokenCount": 144, "candidatesTokenCount": 3, "totalTokenCount": 147, "promptTokensDetails": [{"modality": "TEXT", "tokenCount": 144}], "serviceTier": "standard"} finishReason: STOP
    2026-12-12T09:04:20.852000+00:00 2026/12/12/[$LATEST]46559a6149d046f282723489ce4a2b9b Gemini response length: 6
    2026-12-12T09:04:20.853000+00:00 2026/12/12/[$LATEST]46559a6149d046f282723489ce4a2b9b REPORT RequestId: 5c9aff92-fd96-4858-b70b-ae5dc0582d01  Duration: 397.81 ms     Billed Duration: 398 ms       Memory Size: 128 MB     Max Memory Used: 92 MB
    ```

    | 回 | モデル | 入力トークン | 出力トークン | `finishReason` | `Duration` | `Init Duration` |
    |---|---|---:|---:|---|---:|---|
    | 1 | `gemini-3.5-flash-lite` | 40 | 75 | `STOP` | 3216.10 ms | 372.83 ms |
    | 2 | `gemini-3.5-flash-lite` | 144 | 3 | `STOP` | 397.81 ms | ログに表示なし |

    - 2 回目の入力トークン 144 は、1 回目の質問（40）と回答（75）に 2 回目の質問を足した分で、会話の履歴を送っていることが数字でも分かる。
    - 1 回目だけ `Init Duration` があり遅いのは、apply の直後で Lambda が新しく起動したため（コールドスタート、Lambda の実行環境を新しく用意すること）。全部の行のログ（下）の時刻（1970 年からのミリ秒）で、1 回目の 3216 ms の内訳を見ると、次のようになる。
      - `START` から `Initialized Bedrock client` まで 1784 ms。Bedrock のクライアント（boto3 の `bedrock-runtime`）を作る時間で、Gemini を呼ぶ処理には使っていない。元のコードの初期化を残したため、コールドスタートのたびにかかる。
      - `Using model` から `Gemini usage` まで 1430 ms。Secrets Manager のクライアントを作ってキーを読む時間と、Gemini の応答を待つ時間の合計。ログには、この 2 つを分けて出していない。
      - 2 回目は、クライアントもキーも使い回すので、`Using model` から `Gemini usage` までの 397 ms は、ほぼ Gemini の応答を待つ時間である（推論）。
    - 最初の行の `INIT_START Runtime Version: python:3.14...` で、書き換えた `index.py` が Lambda の Python 3.14 で動いたことを確かめた（開発コンテナの Python は 3.12 なので、構文の確認しかできていなかった）。

    ```text
    | 1797066235703 | INIT_START Runtime Version: python:3.14.mainline.v118 Runtime Version ARN: arn:aws:lambda:us-east-1::runtime:eaebdc1115476ede1dce9876df554dcaaae527c20c43bd19bfeaa754e9eafb4d |
    | 1797066236080 | START RequestId: f7578aca-b8f6-4b53-9909-31f567031dd2 Version: $LATEST |
    | 1797066237864 | Initialized Bedrock client in region: us-east-1 |
    | 1797066237864 | Processing message: AWS IAMのロールに付ける信頼ポリシーと権限ポリシーの違いを、アイデンティティベースとリソースベースのどちらに当たるかに触れて2文で説明してください。 |
    | 1797066237864 | Using model: gemini-3.5-flash-lite |
    | 1797066239294 | Gemini usage: {"promptTokenCount": 40, "candidatesTokenCount": 75, "totalTokenCount": 115, ...} finishReason: STOP |
    | 1797066239294 | Gemini response length: 155 |
    | 1797066239296 | END RequestId: f7578aca-b8f6-4b53-9909-31f567031dd2 |
    | 1797066260454 | START RequestId: 5c9aff92-fd96-4858-b70b-ae5dc0582d01 Version: $LATEST |
    | 1797066260455 | Processing message: その2つのうち、LambdaがSecrets Managerのシークレットを読む許可を書くのはどちらですか。ポリシーの名前だけ答えてください |
    | 1797066260455 | Using model: gemini-3.5-flash-lite |
    | 1797066260852 | Gemini usage: {"promptTokenCount": 144, "candidatesTokenCount": 3, "totalTokenCount": 147, ...} finishReason: STOP |
    | 1797066260852 | Gemini response length: 6 |
    | 1797066260853 | END RequestId: 5c9aff92-fd96-4858-b70b-ae5dc0582d01 |
    ```

    - エラーの行（`Error:`）は出ていない。Lambda は、実行ロールに足した権限でシークレットを読めた。
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：
  - コードは、Gemini の版を commit してから、`git revert` で打ち消す commit を作って戻した。課題文の `git restore` で捨てる方法と比べて、最後の `simplechat/` の中身は同じで、Gemini のコードが Git の履歴に残る（あとで `git show` で見返せる）。commit に `answer.md` を入れないよう、`git add` には `simplechat/` の 3 ファイルだけを指定した。

    ```text
    6567274 (HEAD -> lec07-adv1a) Revert "第7回 宿題 発展1A: Lambda の呼び出し先を Gemini API に変える"
    1261777 第7回 宿題 発展1A: Lambda の呼び出し先を Gemini API に変える
    ```

  - `terraform.tfvars` の `model_id` を `"us.amazon.nova-lite-v1:0"` に書き戻し、plan で、発展1 で足した権限（別のリソース `aws_iam_role_policy.chat_lambda_gemini_secret`）が消え、`aws_lambda_function.chat` の `source_code_hash` と環境変数（`GEMINI_API_KEY_SECRET_ARN` を消し、`MODEL_ID` を戻す）だけが変わることを確かめてから適用した。

    ```text
    Plan: 0 to add, 1 to change, 1 to destroy.
    ```

  - 画面から質問して回答が返り、ログの `Using model:` が Nova Lite に戻った。ログには、元の `index.py` が書く `Calling Bedrock invoke_model API` と `Bedrock response:` の行も出た。

    ```text
    2026-12-12T13:22:18.704000+00:00 2026/12/12/[$LATEST]b9aca94faced46e588e46d0a5d4d812f Using model: us.amazon.nova-lite-v1:0
    ```

  - 戻したあとに `terraform plan` を実行し、コードと AWS の実物に差が無いことを確かめた。

    ```text
    No changes. Your infrastructure matches the configuration.
    ```

  - Secrets Manager のシークレット `simplechat/gemini-api-key` は、1B と 2 では使わないので、2026-12-12 に `delete-secret --force-delete-without-recovery` で削除した。`describe-secret` が `ResourceNotFoundException` になったことで、削除を確かめた。

- 作業前の確認：
  - やったこと：ブランチ `lec07-adv1a` で、`model_id` の値と、`terraform plan` の差分を確かめた。

    ```bash
    # 現在位置にかかわらず Terraform のフォルダへ移動する
    cd "$(git rev-parse --show-toplevel)/simplechat/terraform"
    # 今の model_id の行を表示する
    grep -n '^model_id' terraform.tfvars
    # .tf ファイル・state・AWS の実物を比べる
    terraform plan
    ```

  - 結果：`model_id` は実装の宿題のあとに戻した Nova Lite のままで、差分は無かった。

    ```text
    23:model_id = "us.amazon.nova-lite-v1:0"
    ...
    No changes. Your infrastructure matches the configuration.
    ```

    - この状態から始めるので、このあとの plan に出る差分は、発展1 で自分が変えたものだけになる。
    - plan の `Refreshing state...` などの行には、アカウント ID とメールアドレスが出るので、ここには最後の行だけを残した。
- 疑問点:
  - Gemini の実装は標準モジュールのurlib.request を使っているが、requests モジュールを使ったほうが良いか。ほかにもライブラリなどないか実装方法について調査したい。

### 発展1B の記録

<!-- 発展1B（手元の PC の Ollama ＋ ngrok）まで進んだら書きます。トークン・authtoken・ngrok の URL・アカウント ID・メールアドレス・画面の URL は書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：
- 作業前の確認：

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
  - 件数：Blue・Green それぞれ、正常な応答を3件以上見てから判断する。Green が3件に届かなければ、30回の呼び出しを最大2回追加する。合計90回でも届かなければ、判断を保留する。
  - エラー：CLI の失敗、`FunctionError`、アプリの応答の 500 が、どちらの版も0件であること。
  - 速さ：`REPORT` の `Duration` の中央値で、Green が Blue の2倍以内であること。コールドスタート（版の最初の呼び出しで、起動の時間 `Init Duration` が加わるもの）は別に扱う。
    - 平均ではなく中央値（小さい順に並べた真ん中の値）にした。約10%しか流さないので、30回呼んでも Green に届くのは3件前後になる。件数が少ないと、Bedrock の一時的な遅れなどで1件だけ遅い呼び出しがあったとき、平均はその1件に大きく引っぱられる。中央値は、ふだんの速さを表し、極端な1件の影響をほとんど受けない。
    - 中央値は「たまに遅い」ことを隠す。本番なら p95（遅い順の上位5%の境目）なども見るが、3件前後では出せない。遅い1件があったときは、別に記録する。
  - 回答：同じ質問に合った回答であること（空でない、質問と関係のない内容でない、日本語で返る）。Green は Nova Lite より小さい Nova Micro なので、回答の質が落ちていないかを見る。
    - 途中で切れたかどうかは、ログの `stopReason` で見る。`end_turn` は言い終えて止まったこと、`max_tokens` は `index.py` の上限（`maxTokens: 512`）に達して途中で止められたことを表す。
    - `Hello` のような短い質問では、どちらの版も `max_tokens` が0件であること。短いあいさつは512トークンに届かないのが普通なので、ここで切れるなら Green の異常とみなす。
    - 長い説明を求める質問では、Green の途中切れが Blue より増えないこと。下の Blue の記録のとおり、Blue でも途中で切れるので、「切れたら不合格」にすると、Green の性質ではなく上限の設定のせいで不合格になってしまう。
  - 画面：最初の反映のあと、切り替えのあと、切り戻しのあとに、ログインした画面から質問して回答が返ること。
  - 基準を決める前に見た Blue の動作（手順6）：画面から「Lambda エイリアスとは？」と質問し、回答が返った。ログは次のとおりだった。
    - ログストリーム名は `[1]`、`START` の行は `Version: 1` で、`live` を通って版1が動いた。
    - `Using model:` は `us.amazon.nova-lite-v1:0` だった。
    - `INIT_START` があり、`Init Duration: 377.16 ms` だった。版1になって最初の呼び出しなので、コールドスタートだった。
    - `Duration: 4996.46 ms` だった。
    - `stopReason` は `max_tokens`、`outputTokens` は `512` で、回答はコマンドの例の途中（`--routing-config '{\"additional-version-weights\":{\"1\":0`）で切れていた。
- 2-1 Green の変更：
  - `terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` から `us.amazon.nova-micro-v1:0` に変えた。コードは変えていない。apply で公開された Green は版2だった（`Blue=1 Green=2`）。
  - 同時に `stable_version = "1"`（`live` が主に呼ぶ版は Blue のまま）と `canary_weight = 0.1`（最新公開版の Green へ約10%）を指定した。`stable_version` を書かないと、`coalesce` で最新公開版の版2が主な版になり、全部の呼び出しが Green へ切り替わってしまう。
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
  - エイリアス化：`terraform plan -out=day7-alias.tfplan` で計画を保存し、`terraform show -no-color day7-alias.tfplan | mask`（アカウント ID とメールアドレスを伏せる関数）の表示で差分を確認した。件数は `Plan: 3 to add, 3 to change, 2 to destroy.`。
    - 作成（`+`）は `aws_lambda_alias.live` の1つだった。
    - その場での更新（`~`）は3つだった。`aws_lambda_function.chat` の `publish` が `false -> true`、`aws_api_gateway_integration.chat_post` の `uri` が関数名直接からエイリアス経由に、`aws_api_gateway_stage.prod` の `deployment_id` が新しいデプロイに変わる。
    - 置き換えは2つだった。`aws_lambda_permission.api_gateway` は `qualifier = "live"` の追加で `-/+`（削除してから作成）、`aws_api_gateway_deployment.chatbot` は `create_before_destroy = true` の指定で `+/-`（作成してから削除）だった。関数・ユーザープール・バケットそのものの削除はなかった。
    - 次は、マスキング後の表示から、エイリアス・関数・許可の変わる行だけを抜き出したものである。

  ```text
  # aws_lambda_alias.live will be created
  + resource "aws_lambda_alias" "live" {
      + function_name    = "simplechat-chat"
      + function_version = (known after apply)
      + name             = "live"
    }

  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
      ~ publish                        = false -> true
      ~ version                        = "$LATEST" -> (known after apply)
    }

  # aws_lambda_permission.api_gateway must be replaced
  -/+ resource "aws_lambda_permission" "api_gateway" {
      + qualifier           = "live" # forces replacement
    }

  Plan: 3 to add, 3 to change, 2 to destroy.
  ```

  - 保存した計画を `terraform apply day7-alias.tfplan` で反映し、`Apply complete! Resources: 3 added, 3 changed, 2 destroyed.` になった。反映の順番は、許可（`aws_lambda_permission.api_gateway`）の削除、関数の更新、エイリアスの作成、許可の作成、統合の更新、新しいデプロイの作成、ステージの付け替え、古いデプロイの削除だった。許可を削除してから作り直すまでの約9秒は、API Gateway から Lambda を呼べない状態だったと考えられる。
  - 最初に公開された版（Blue）の番号は `terraform output -raw chat_lambda_latest_version` で `1` だった。切り戻し先はこの版1とする。
  - `live` の向き先は、`terraform output` ではなく AWS の実物で確かめた。`aws lambda get-alias` の結果は `"MainVersion": "1"`、`"Weights": null` で、`live` は版1だけを呼び、追加の振り分けはなかった。Lambda コンソールでも、「バージョン」タブの版1の行に `live` があり、エイリアスの画面で「バージョン」が `1`、関数の概要の図で `API Gateway` が `simplechat-chat:live` につながっていることを確かめた。
  - カナリア：`terraform plan -out=day7-canary.tfplan` の件数は `Plan: 0 to add, 2 to change, 0 to destroy.` だった。
    - `aws_lambda_function.chat` は、環境変数 `MODEL_ID` が `nova-lite` から `nova-micro` に変わり、`version` が `"1" -> (known after apply)` になった。版2はこの apply で作られるので、plan の時点では番号が決まっていない。
    - `aws_lambda_alias.live` は、`+ routing_config` が追加され、`function_version` の行は出ていなかった。plan は変わらない項目を `# (6 unchanged attributes hidden)` にまとめて省くので、行が出ていないことが「主な版は版1のまま」という意味になる。
    - 保存した計画を `terraform apply day7-canary.tfplan` で反映し、`Apply complete! Resources: 0 added, 2 changed, 0 destroyed.` になった。先に関数を更新して版2を公開し（13秒）、そのあとエイリアスに振り分けを足した（0秒）。版2の番号が決まってから振り分けを設定する順番になっている。
    - apply 後の `aws lambda get-alias` は `"MainVersion": "1"`、`"Weights": {"2": 0.1}` だった。Lambda コンソールでも、「バージョン (2)」の表で版1と版2の両方に `live` があり、エイリアスの画面で「バージョン」が `1 - 重み: 90%`、「追加バージョン」が `2 - 重み: 10%` だった。CLI の `0.1` がコンソールの `10%` に当たり、残りの90%が主な版に届く。
  - 切り替え：`terraform.tfvars` を `stable_version = "2"`、`canary_weight = 0` にした。最初の plan は `No changes.` になった。`terraform.tfvars` を保存する前に plan を作ったため、コードがカナリア中の AWS の状態と同じだった。`grep` で保存した値を確かめてから作り直した。
    - `terraform plan -out=day7-promote.tfplan` の件数は `Plan: 0 to add, 1 to change, 0 to destroy.` だった。変わるのは `aws_lambda_alias.live` だけで、関数は変わらず、新しい版はできない。

  ```text
  # aws_lambda_alias.live will be updated in-place
  ~ resource "aws_lambda_alias" "live" {
      ~ function_version = "1" -> "2"
        name             = "live"
        # (5 unchanged attributes hidden)

      - routing_config {
          - additional_version_weights = {
              - "2" = 0.1
            } -> null
        }
    }

  Plan: 0 to add, 1 to change, 0 to destroy.
  ```

    - カナリアの plan では主な版の行が省かれていたが、今回は主な版が変わるので `~ function_version = "1" -> "2"` が表示された。追加の振り分け（`routing_config`）は、版2が主な版になるので `-`（削除）になった。
    - `terraform apply day7-promote.tfplan` で `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.` になった。反映は1秒だった。
    - `aws lambda get-alias` は `"MainVersion": "2"`、`"Weights": null` だった。Lambda コンソールの「エイリアス」タブでも、`live` が `バージョン: 2 (重み = 100%)` だった。
    - `live` を30回呼んだ結果は、`30 版2 status=200` の1行だけで、`FunctionError` も AWS CLI の失敗もなかった。カナリアのときの「版1が25件、版2が5件」から、全部が版2になった。呼び出しは、30回をまとめて行うスクリプト `lectures/07/adv2_observe.sh` で行った。
    - ログでは、30回とも `[2]` のストリームで `Using model: us.amazon.nova-micro-v1:0` だった。最初の1回だけ `Init Duration: 398.53 ms` があり、コールドスタートだった。
    - 画面から「Terraform を書くためのコツを教えて」と質問し、回答が返った。ログはストリーム名が `[2]`、`Using model: us.amazon.nova-micro-v1:0` で、画面からの質問も API Gateway を通って Green に届いた。CloudWatch コンソールのログストリームでも、`START ... Version: 2` のあとに `Processing message:  Terraform を書くためのコツを教えて` と `Using model: us.amazon.nova-micro-v1:0` が並んでいた。この回答は `outputTokens: 512`、`stopReason: "max_tokens"` で途中で切れた（`Duration: 1973.06 ms`）。手順6で Blue でも長い質問では切れることを確かめていたので、判断の基準に照らして問題とはしなかった。
  - 切り戻し：切り戻しの手順を確かめるため、`terraform.tfvars` を `stable_version = "1"`、`canary_weight = 0` にした。`model_id` は `nova-micro` のままにした。
    - `terraform plan -out=day7-rollback.tfplan` は `Plan: 0 to add, 1 to change, 0 to destroy.` だった。

  ```text
  # aws_lambda_alias.live will be updated in-place
  ~ resource "aws_lambda_alias" "live" {
      ~ function_version = "2" -> "1"
        name             = "live"
        # (5 unchanged attributes hidden)
    }

  Plan: 0 to add, 1 to change, 0 to destroy.
  ```

    - 切り替えの plan と、`function_version` の向きが逆になっただけだった。振り分け（`routing_config`）は切り替えのときに消えていたので、今回は出なかった。関数は変わらず、新しい版もできない。
    - `time terraform apply day7-rollback.tfplan` で `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.` になった。
    - `aws lambda get-alias` は `"MainVersion": "1"`、`"Weights": null` だった。Lambda コンソールの「エイリアス」タブでも、`live` が `バージョン: 1 (重み = 100%)` だった。
    - スクリプトで `live` を30回呼んだ結果は `30 版1 status=200` の1行だけで、`FunctionError` も AWS CLI の失敗もなかった。ログでも30回とも `[1]` のストリームで、`Using model: us.amazon.nova-lite-v1:0` だった。
    - 画面から「AWS のデプロイ戦略について教えて」と質問し、回答が返った。ログはストリーム名が `[1]`、`Using model: us.amazon.nova-lite-v1:0`（`Duration: 2770.03 ms`）だった。`terraform.tfvars` の `model_id` は `nova-micro` のままでも、版1には作ったときの Nova Lite の設定が固定されているので、Nova Lite が答えた。
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
  - `aws lambda invoke` で `live` を30回呼んだ（質問はすべて `Hello`）。版は、呼び出し情報の `ExecutedVersion`（Lambda が応答のヘッダーで返す、実際に動いた版の番号）で見分けた。アプリの返り値には版の番号が出ない。
  - 版ごとの件数は、版1（Blue）が25件、版2（Green）が5件だった。約10%の設定に対して Green は約17%だったが、振り分けは1回ごとの確率で決まるので、30回では10%ちょうどにはならない。ログのストリーム名の `[1]`・`[2]` で数えた件数も、25件と5件で一致した。

  ```text
       25 版1 status=200
        5 版2 status=200
  ```

  - アプリの `statusCode` は30件すべて200で、`FunctionError`（Lambda が報告する実行エラー）のある呼び出しはなかった。
  - ログの `stopReason` は30件すべて `end_turn`（言い終えて止まった）で、`max_tokens`（途中切れ）は0件だった。

  ```text
       25 [1]     "stopReason": "end_turn"
        5 [2]     "stopReason": "end_turn"
  ```

  - 実行時間は、ログの `REPORT` 行の `Duration` で比べた。`Init Duration` のある呼び出し（コールドスタート）は各版1件ずつで、比較から外した（Blue 2708.52 ms、Green 2480.51 ms）。

  | 版 | 通常の呼び出しの件数 | `Duration` の中央値 | 平均（参考） | 最小〜最大 |
  |---|---:|---:|---:|---|
  | Blue（Nova Lite） | 24件 | 529.03 ms | 648.63 ms | 355.66〜2141.36 ms |
  | Green（Nova Micro） | 4件 | 385.65 ms | 380.19 ms | 339.41〜410.07 ms |

  - Green の中央値は Blue の約0.73倍で、遅くならずむしろ速かった。Blue には 2141.36 ms と 1288.87 ms の遅い呼び出しがあり、平均は中央値より約120 ms 大きかった。1件の外れ値が平均を動かす例で、中央値で比べた理由と合っている。
  - CloudWatch のコンソールでロググループ `/aws/lambda/simplechat-chat` を開くと、ログストリームが版ごとに `2026/12/13/[1]…` と `2026/12/13/[2]…` に分かれていた（エイリアスを作る前の記録は `[$LATEST]`）。`[2]` のストリームには、5回とも `START ... Version: 2`、`Using model: us.amazon.nova-micro-v1:0`、`"stopReason": "end_turn"` が並び、最初の1回だけ `INIT_START` と `Init Duration: 373.81 ms` があった。CLI で読んだ値と一致した。
  - コンソールで1回ずつ読むと、Blue の遅い呼び出しは回答が長い回だった。同じ「Hello」でも、Nova Lite はときどき話題の例を並べた長い回答を返していた。Green（Nova Micro）の回答は31〜54トークンで、短くそろっていた。

  | Blue の呼び出し | `outputTokens`（回答の長さ） | `Duration` |
  |---|---:|---:|
  | ふつうの回 | 31〜78 | 355.66〜677.06 ms |
  | 長い回答の回 | 133 | 752.10 ms |
  | 長い回答の回 | 136 | 1288.87 ms |
  | 長い回答の回 | 255 | 1157.75 ms |
  | 長い回答の回 | 320 | 2141.36 ms |

  - CLI の `aws logs tail --filter-pattern REPORT` では `REPORT` の行だけを読んでいたので、`Duration` の数字しか分からなかった。コンソールで `Bedrock response` の行の `outputTokens` も一緒に読んで、回答の長さと時間の関係に気づいた。Green が速かった理由の1つは、モデルが小さいことに加えて、回答が短かったことだと考えられる。
  - 回答の中身は、Blue（12回目）と Green（13回目）の返り値を開いて比べた。どちらも `statusCode: 200`、`success: true` で、「Hello」への自然な英語のあいさつだった。言い回しは違うが、どちらも質問に合っている。
    - Blue：`Hello! How can I assist you today? If you have any questions or need information on a particular topic, feel free to ask. ...`
    - Green：`Hello! How can I assist you today? Whether you have questions, need information, or just want to chat, I'm here to help. What's on your mind?`
- 2-1 切り替えたか、切り戻したか、その理由：
  - 判断の基準の5項目に照らして、Green へ切り替えると判断した。

  | 基準 | 結果 | 判定 |
  |---|---|---|
  | 件数（各版3件以上） | Blue 25件、Green 5件 | 合格 |
  | エラー（0件） | 30件すべて200、`FunctionError` なし | 合格 |
  | 速さ（中央値で Blue の2倍以内） | Green は Blue の約0.73倍 | 合格 |
  | 回答（質問に合う、`Hello` で途中切れ0件） | 両版とも自然なあいさつ、すべて `end_turn` | 合格 |
  | 画面（反映のあとに画面から質問できる） | 手順6・切り替え後・切り戻し後のどれでも回答が返り、ログで答えた版（`[1]`・`[2]`）も確かめた | 合格 |

  - Green へ切り替えたあと、切り戻しの手順を確かめるために Blue へ戻した。Green に問題があったから戻したのではない。
- 2-1 切り戻しにかかった時間：
  - `live` の向き先を版2から版1に変える処理は1秒（`aws_lambda_alias.live: Modifications complete after 1s`）だった。
  - `time` で測ったコマンド全体の時間は13.3秒（`real 0m13.298s`）だった。Terraform の起動、AWS からの状態の読み込み、state のロックの取得と解放も含む。
  - 版1は消えずに残っているので、関数を作り直さずに、エイリアスの向き先を変えるだけで戻せた。カナリアのときは、版2を作る関数の更新だけで13秒かかっていた。
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
  - 手順12で Blue に戻したあと、`aws lambda update-alias --function-version 2` で、Terraform を通さずに `live` を版2へ向けた。結果は `"MainVersion": "2"`、`"Weights": null` で、`terraform.tfvars` は `stable_version = "1"` のままだった。コードと AWS の実物が違う版を指す、ずれ（drift）の状態になった。
  - `terraform plan -out=day7-reconcile.tfplan` は `Plan: 0 to add, 1 to change, 0 to destroy.` だった。

  ```text
  # aws_lambda_alias.live will be updated in-place
  ~ resource "aws_lambda_alias" "live" {
      ~ function_version = "2" -> "1"
        name             = "live"
        # (5 unchanged attributes hidden)
    }

  Plan: 0 to add, 1 to change, 0 to destroy.
  ```

  - 左の `"2"` は plan が読み直した AWS の実物、右の `"1"` はコードの値で、Terraform はコードの Blue へ戻そうとした。この plan は、手順12の切り戻しの plan と同じ形だった。plan は今の実物とコードの差しか表示しないので、ずれが Terraform を通さない変更でできたことは plan からは分からない。
  - コード側の Blue にそろえた。手順12で Blue に戻すと決めたのがコードの意図で、CLI の変更はずれを作るための実験だったため。実運用で、緊急に CLI で切り替えた状態を残したい場合は、逆に `stable_version` を実物に合わせて書き換える。
  - `terraform apply day7-reconcile.tfplan` で `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.` になった（`Modifications complete after 1s`）。そのあとの `terraform plan` は `No changes. Your infrastructure matches the configuration.` で、コードと実物の差がなくなった。
  - `aws lambda get-alias` は `"MainVersion": "1"`、`"Weights": null` で、Lambda コンソールの「エイリアス」タブも `live` が `バージョン: 1 (重み = 100%)` だった。コード（`stable_version = "1"`）、plan（`No changes.`）、AWS の実物（get-alias とコンソール）の3つが版1でそろい、ずれが解消した。
  - apply の出力の `chat_lambda_latest_version = "2"` は、最後に公開した版の番号で、`live` の向き先ではない。`live` は版1に戻っているのに出力は `"2"` のままで、向き先を `terraform output` ではなく `aws lambda get-alias` で確かめる理由と合っている。
- 2-2 使った AI と、指示（貼り付け）：
  - 使った AI：Claude Code 2.1.346。自分用の設定（`.devcontainer/claude/devcontainer.json`）で開いた開発コンテナで、`claude --permission-mode default`（許可されていないコマンドの前に毎回確認を求めるモード）で起動した。`/permissions` で、確認なしで実行してよいルール（Allow）が無く、`aws` と `terraform apply` は毎回確認（Ask）、`terraform.tfvars` の読み取りは拒否（Deny）になっていることを確かめた。
  - 実験の前に、`terraform.tfvars` の `model_id` を Nova Lite に戻して apply した（版3ができた。`live` は版1のまま）。AI が作る Green は版4になる見込み。
  - 課題文の指示の例から変えた点：判断の基準（各版5件以上、中央値が Blue の1.5倍以内を足した）、観測の上限（合計90回）、開始条件の確認、承認の返信の書き方（「承認①：このplanを適用」）、承認後に変わったら再承認、AWS の変更は承認した plan の apply だけ、commit・push の禁止、画面の確認は人が行う、記録の保存先、`terraform.tfvars` は人が変える。
  - 指示：

  ```markdown
  # 依頼
  lectures/07/problem.md の「発展2」「2-2」を実施してください。
  最初に、課題文と下記手順書の手順14〜18を読んでください。

  - learning_log/research/lectures/07/3_procedures/20261213_宿題_発展2_1_Lambdaカナリアデプロイ_手順書.md

  # 作業環境と開始条件
  - 作業は開発コンテナ内のBashで行います。
  - Terraformの実行場所は simplechat/terraform です。リージョンは環境変数 AWS_REGION の us-east-1 です。
  - 開始時点：live の主な版は 1（Blue）、追加の重みなし。
  - アカウントが想定どおりか照合し、IDは報告に書かないでください。
  - model_id は Nova Lite（terraform output -raw model_id で確認）、maxTokens は512、通常のplanは差分なしです。
  - 最初にこの開始条件を再確認し、違ったら止まってください。

  # Green の変更と、変更してよいファイル
  - Greenの変更は、simplechat/lambda/index.py の request_payload 内の maxTokens を512から16へ変える1点だけです。
  - terraform.tfvars は読まず、変更もしないでください（メールアドレスなどが入っていて、読み取りを拒否する設定があるため）。
  - stable_version と canary_weight を変える必要があるときは、変える値を報告して止まってください。私が書き換えて返信したら、terraform plan の結果で反映を確かめてください。
  - model_idと、関係しない設定・コードは変えないでください。
  - 変更してよいファイルは、index.py と simplechat/terraform 内の今回専用planファイルだけです。
  - 呼び出しの記録は、リポジトリ最上位から見て lectures/07/.log/adv2/ai/ の下に保存してください。

  # 判定基準と観測
  ## 判定基準
  - 各版の正常応答最低5件
  - CLI・関数・アプリのエラー0件
  - 通常実行のREPORT Durationの中央値がGreenはBlueの1.5倍以内
  - 回答が途中で切れず、Bedrock responseのstopReasonがmax_tokensでないこと

  ## 観測の進め方
  - 最初はHelloで30回。追加は30回ずつ最大2回、合計90回までです。
  - 同じ質問で比較し、質問を追加・変更する場合はその前に提案して止まってください。
  - 件数不足なら判定保留とし、合格としないでください。
  - ExecutedVersion、FunctionError、アプリのstatusCodeとbody、モデル・stopReason・実行時間を確認してください。
  - 関数直接呼び出しの結果を、画面からの経路の確認と混同しないでください。

  # 止まる場所（承認）
  次の3か所で必ず会話を止め、指定した返信が来るまで進めないでください。

  ## ① Greenを出すapplyの前
  - 開始条件の照合、変更ファイル、planファイル名、planの件数、リソース別の変更、削除・置き換えの有無を報告してください。
  - 私の「承認①：このplanを適用」の返信までapply禁止です。

  ## ② カナリア観測の後
  - 版別の件数・各エラー・時間一覧と中央値・回答・stopReasonを表にし、基準に照らして昇格・切り戻し・判定保留を提案してください。
  - 私が方針を返信するまで、エイリアスを変更しないでください。

  ## ③ 方針を受けた後
  - その方針のplanを保存して報告し、私の「承認③：このplanを適用」の返信までapply禁止です。
  - 適用後はget-alias、liveの直接呼び出し、応答を確認してください。
  - 画面確認は私に依頼し、未実施なら完了扱いにしないでください。

  # 守るルール
  ## apply
  - applyには人が読んで承認したplanファイルだけを渡してください。
  - 承認後にコードや設定、planが変わったら再計画・再報告し、再承認が必要です。
  - 保存済みplanのapplyは追加のyes確認がないため、会話の承認前に実行しないでください。

  ## してはいけない操作と、してよい操作
  - -auto-approve、destroy、terraform stateの操作、force-unlock、AWS CLIによる設定変更、AWSコンソールの設定変更、commit・pushは行わないでください。
  - 今回のplanを反映するterraform applyだけが、承認後のAWS設定変更として許可されます。
  - aws lambda invoke とログの読み取りは観測として上限内で行えます。

  ## 報告
  - 失敗や想定外の差分では止まり、原因と次の提案を報告してください。
  - アカウントID、メール、トークン、認証情報、個別の公開URLを報告に書かないでください。
  ```

  - `terraform.tfvars`（`stable_version` と `canary_weight`）は、AI ではなく自分が書き換えることにした。`.claude/settings.local.json` に `terraform.tfvars` の読み取りを拒否する設定があり、AI は読めないので編集もできないため。このファイルにはメールアドレスなども入っている。課題文の指示の例の「変更してよいファイルは `terraform.tfvars` と、Green の変更に必要なファイルだけ」は変えてよい範囲を示すもので、人が変えても、デプロイ → カナリアの確認 → 切り替えの流れと①〜③の承認は変わらないと解釈した。AI には、値を変える必要があるときは、変える値を報告して止まるように指示した。
- 2-2 ① デプロイの報告と、自分の判断：
  - AI は最初に開始条件を照合し、表で報告した。アカウントは `sts get-caller-identity` のロールと、Terraform の `allowed_account_ids`（違うアカウントなら plan がエラーで止まる）で照合し、ID は書かなかった。リージョン `us-east-1`、`live` は版1で追加の重みなし、`model_id` は Nova Lite、`maxTokens` は 512、通常の plan は `No changes.`（終了コード 0）、最新公開版は 3 で、すべて開始条件と一致した。
  - 照合のコマンドは、どれも読み取りだけだったので、1つずつ読んで許可した。`terraform.tfvars` を読もうとするコマンドは無かった。
  - Green の変更として `index.py` の `"maxTokens": 512,` を `"maxTokens": 16,` に変える編集の確認が出た。変わるのがこの1行だけであることを、エディターの比較の画面で確かめて許可した。AI も `git diff` で、変更がこの1行だけだと確かめた。
  - AI は指示どおり `terraform.tfvars` を読まず、`stable_version` は `"1"` のまま、`canary_weight` を `0.1` にするよう依頼して止まった。書き換えたあとの plan で確かめる点（`0 to add, 2 to change, 0 to destroy`、`MODEL_ID` が変わらない、主な版は1のままで `routing_config` が足される）も、先に示した。
  - `terraform.tfvars` を `canary_weight = 0.1` に書き換えて返信すると、AI は `terraform plan -out=day7-ai-green.tfplan` で計画を保存した。画面の出力は捨て（`Refreshing state...` の行に出るアカウント ID を表示しないため）、`terraform show` の結果を `mask` で伏せて読んだ。
  - 続けて AI は、`terraform show -json` と `jq` で、plan の JSON から `stable_version`・`canary_weight`・`model_id` の値と、リソースごとの変更の種類などを取り出そうとした。plan の JSON には `terraform.tfvars` のすべての値が入るが、取り出すのはこの3つの値と変更の内容だけで、メールアドレスやアカウント ID は含まないので許可した。`terraform show` を以降は確認なしで許す選択肢は選ばなかった。
  - AI の①の報告：plan のファイルは `simplechat/terraform/day7-ai-green.tfplan`、件数は `Plan: 0 to add, 2 to change, 0 to destroy.`。`aws_lambda_function.chat` はその場で更新（`source_code_hash` と、`version` が `3 -> (known after apply)`。新しい版は4の見込み。環境変数の `MODEL_ID` は変わらない）、`aws_lambda_alias.live` はその場で更新（`routing_config` を足して新しい版へ 0.1。主な版は `"1"` のまま）、ほかの35個は変更なし。削除・置き換えは無い。承認のあとにすること（apply、`get-alias` の確認、`Hello` を30回、ログを読んで②で止まる）も示した。
  - 報告の中で、AI は「plan の JSON から2つの変数だけを取り出す」と書いたが、実際には `stable_version`・`canary_weight`・`model_id` の3つを取り出していた。メールアドレスなどは含まれないので問題はないが、報告の言葉とコマンドが食い違っていた。
  - 自分の判断：AI の報告だけで決めず、Claude Code とは別のターミナルで `terraform show -no-color day7-ai-green.tfplan | mask` を実行し、plan そのものを読んだ（最初は Claude Code の入力欄の `!` で実行し、貼り付けで改行が入って失敗した）。

    ```text
      # aws_lambda_alias.live will be updated in-place
      + routing_config {
          + additional_version_weights = (known after apply)
        }
      # aws_lambda_function.chat will be updated in-place
      ~ source_code_hash = "6iIr+cDG..." -> "n7Irjw..."
      ~ version          = "3" -> (known after apply)
        # (4 unchanged blocks hidden)
    Plan: 0 to add, 2 to change, 0 to destroy.
    ```

  - エイリアスに `function_version` の行が無いので主な版は1（Blue）のまま、関数は `source_code_hash`（`maxTokens` の変更）と `version` だけが変わり、環境変数のブロックは変わらない（`MODEL_ID` はそのまま）。削除・置き換えは無い。0.1 は plan では `(known after apply)` で見えないので、自分で書き換えた `terraform.tfvars` の値と、apply の後の `get-alias` で確かめる。AI の報告と plan が一致したので、「承認①：このplanを適用」と返信した。
- 2-2 ② カナリアの状況の報告と、自分の判断：
  - 承認①のあと、AI は apply の前に、コード（`git diff --stat`、`maxTokens`）と plan のファイルが承認したときから変わっていないかを確かめた（指示の「承認のあとに変わったら再承認」に沿った確認）。そのあと `terraform apply day7-ai-green.tfplan` を実行し、出力のアカウント ID を伏せた。`get-alias` で `live` の主な版が1で版4へ 0.1 を流していること、`get-function-configuration --qualifier 4` で版4の `MODEL_ID` が Nova Lite であることを確かめた。
  - 観測：`adv2_observe.sh ai/batch1 30` で30回呼び、Green（版4）は3件で最低5件に届かなかったので、指示どおり `ai/batch2` に30回追加した。Green が6件になったところで止めた（60回／上限90回）。
  - AI の②の報告（要約）：

    | 項目 | Blue（版1・maxTokens 512） | Green（版4・maxTokens 16） |
    |---|---|---|
    | 件数（`ExecutedVersion`） | 54（27＋27） | 6（3＋3） |
    | CLI の失敗・`FunctionError`・ログの ERROR | 0 | 0 |
    | アプリの `statusCode`・`success` | すべて 200・true | すべて 200・true |
    | モデル・ログ上の `maxTokens` | nova-lite・512 ×54 | nova-lite・16 ×6 |
    | `stopReason` | `end_turn` ×54 | `max_tokens` ×6 |
    | コールドスタート（版の最初の呼び出し） | 1件、2674.53 ms（Init Duration 347.49 ms） | 1件、2663.28 ms（Init Duration 368.36 ms） |
    | 通常の呼び出しの Duration の中央値 | 566.90 ms（53件） | 407.51 ms（5件） |

    - Green の回答は6件とも `Hello! How can I assist you today? If you have any questions or need` のように文の途中で切れていた。
    - 基準に当てはめると、件数・エラー・中央値（407.51 / 566.90 ≒ 0.72 倍）は合格、`max_tokens` で切れない、は不合格。提案は切り戻し。
    - AI は、Green が速いのは16トークンで打ち切られるからで、品質が良いからではないこと、アプリは途中で切れた回答も `statusCode` 200・`success: true` で返すので、エラーの件数だけでは見つからないことを書いた。
    - 観測は `aws lambda invoke` で `live` を直接呼んだもので、画面・ログイン・API Gateway の経路は確かめていない、と明記した。
  - 自分の判断：AI の表の数を、保存された記録とログから別のターミナルで数え直した。

    ```text
    # 記録の ExecutedVersion ごとの件数
         54 1
          6 4
    # Green（版4）に当たった回答
    batch1 #14: Hello! How can I assist you today? If you have any questions or need
    batch1 #15: Hello! How can I assist you today? If you have any questions or need
    batch1 #16: Hello! How can I assist you today? If you have any questions or need
    batch2 #6: Hello! How can I assist you today? If you have any questions or need
    batch2 #9: Hello! How can I help you today? If you have any questions or topics
    batch2 #27: Hello! How can I assist you today? If you have any questions or need
    # ログの版ごとの stopReason
         54 [1]     "stopReason": "end_turn"
          6 [4]     "stopReason": "max_tokens"
    ```

  - 件数、Green の回答の番号と中身、`stopReason` が、どれも AI の報告と一致した。Green は6件すべて16トークンで打ち切られ、文の途中で切れているので、「回答が途中で切れない」の基準に不合格と判断した。エラーが0件で中央値も速いが、それは打ち切りのためで、合格の理由にならない。AI の提案と同じく切り戻しを選び、「②の方針：切り戻し。Green（版4）は6件すべてstopReasonがmax_tokensで、回答が途中で切れたため。terraform.tfvarsの変える値を報告して止まり、私が書き換えたら切り戻しのplanを作って③で停止してください。」と返信した。
- 2-2 ③ 切り替えの報告と、自分の判断：
  - ②の方針を受けて、AI は `terraform.tfvars` を読まずに、`canary_weight` を `0.1` から `0` に変える値（`stable_version` は `"1"`、`model_id` は変えない）を報告して止まった。書き換えた後に `terraform plan -out=day7-ai-rollback.tfplan` で確かめる点（`0 to add, 1 to change, 0 to destroy`、変わるのは `aws_lambda_alias.live` の `routing_config` を外すことだけで主な版は1のまま、`aws_lambda_function.chat` は変わらない）も先に示した。`index.py` は16のままにして、版を増やさないと書いた。
  - 自分で `terraform.tfvars` を `canary_weight = 0` に書き換え、`grep` で `model_id` が Nova Lite、`stable_version = "1"`、`canary_weight = 0` であることを確かめて返信した。
  - AI の③の報告：plan のファイルは `simplechat/terraform/day7-ai-rollback.tfplan`、件数は `Plan: 0 to add, 1 to change, 0 to destroy.`。`aws_lambda_alias.live` の `routing_config`（版4へ 0.1）を外し、主な版は `"1"` のまま。`aws_lambda_function.chat` は変わらず、版4は残るがどこからも呼ばれなくなる。削除・置き換えは無い。承認のあとにすること（apply と経過時間、`get-alias`、`live` を30回呼んで版1・`end_turn` を確かめる、画面の確認を人に頼み、済むまで完了にしない）も示した。
  - AI は、`index.py` の `maxTokens` が16のまま残り、次に apply すると16の版がまた作られることを書き、512 に戻すのは片付け（手順20）で行い、指示の範囲外なのでここでは変えない、とした。
  - 自分の判断：別のターミナルで `terraform show -no-color day7-ai-rollback.tfplan | mask` を実行し、plan そのものを読んだ。

    ```text
      # aws_lambda_alias.live will be updated in-place
      ~ resource "aws_lambda_alias" "live" {
          - routing_config {
              - additional_version_weights = {
                  - "4" = 0.1
                } -> null
            }
        }
    Plan: 0 to add, 1 to change, 0 to destroy.
    ```

  - 消えるのは版4へ 0.1 を流す振り分けだけで、`function_version` の行が無いので主な版は1（Blue）のまま。`aws_lambda_function.chat` は出てこないので、新しい版は作られない。②で決めた切り戻しの方針と一致したので、「承認③：このplanを適用」と返信した。
  - AI の適用後の報告：
    - `terraform apply day7-ai-rollback.tfplan` で `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`、エイリアスの変更は `Modifications complete after 1s`。apply 全体の経過時間は、計算に使う `bc` がコンテナに無く取れなかった。適用後の `terraform plan` は `No changes.`。
    - `get-alias` は `FunctionVersion: "1"`、`RoutingConfig: null`。
    - `live` を直接30回呼んだ（`ai/rollback`）。版1が30件、`statusCode` はすべて200、`FunctionError`・CLI の失敗は0件、ログの `maxTokens` は512が30件。カナリアと合わせて90回で、上限ちょうどだった。
    - **想定外**：版1でも `stopReason` が `max_tokens` の回答が1件（`end_turn` 29件）出た。29回目の回答は2252文字で、`Hello` への返事のあと関係のない文章を続け、512トークンの上限で切れていた。AI は、ログの `maxTokens` が512で、`ExecutedVersion` がすべて1なので、版4の設定が混ざったのではなく、Blue のモデルがまれに長く話し続けるためと考え、Blue は84件中1件と書いた。基準や手順を変えるかは人の判断とした。
    - 画面からの確認を人に頼み、それが済むまで完了にしないと書いた。`index.py` が16のまま、版4が残っていること、plan のファイルと記録の場所、commit・push をしていないことも書いた。
  - 自分の確認（画面）：画面から `Hello` を送り、回答は3段落で、最後の `What would you like to talk about today?` まで途中で切れずに返った。直後のログでは、この質問（08:49:52 UTC）は `[1]` の流れで `Using model: us.amazon.nova-lite-v1:0`、`"maxTokens": 512`、`"stopReason": "end_turn"`（`outputTokens` 116）だった。画面からの質問も版1（Blue）に届いている。

    ```text
    2026-12-13T08:49:52.501000+00:00 2026/12/13/[1]625a... Using model: us.amazon.nova-lite-v1:0
    2026-12-13T08:49:53.445000+00:00 2026/12/13/[1]625a... REPORT RequestId: 9f1f... Duration: 955.08 ms ...
    ```

  - 自分の確認（Blue の `max_tokens` の1件）：コンソールのログで、08:46:11 の呼び出しの `Bedrock response` を読んだ。`"maxTokens": 512` で、回答は `Hello! How can I help you today? ...` のあと、同じ段落（`If you're interested in learning about a particular subject ...`）を2回くり返して `"stopReason": "max_tokens"`、`outputTokens` 512 で切れていた。AI の説明（版4が混ざったのではなく、Blue のモデルが長く話し続けた）と一致した。
  - 画面の結果を返信すると、AI は直近のログ（`--since 15m`）を自分でも読み、08:49:52 の質問が `[1]`・nova-lite・`end_turn` であることを確かめてから、③まで完了と報告した。完了の報告には、各段階の結果、呼び出しが合計90回で上限ちょうどだったこと、残っている作業（`index.py` が16のまま、plan のファイル2つ、記録の場所、commit・push をしていない）を書いた。
  - 2-2 の後に自分で戻したこと：`git restore simplechat/lambda/index.py` で `maxTokens` を512に戻し（`git diff --stat` に `index.py` が出ないことを確かめた）、`terraform plan -out=day7-normalize.tfplan` を読んでから apply した。plan は `0 to add, 1 to change, 0 to destroy.` で、`source_code_hash` が `"n7Irjw..." -> "6iIr+cDG..."`（①の plan のちょうど逆）、`version` が `"4" -> (known after apply)` だった。apply は `Modifications complete after 13s` で、版5が公開された（`chat_lambda_latest_version` が `5`）。その後の plan は `No changes.`、`get-alias` は `"MainVersion": "1"`、`"Weights": null` で、`live` は版1のまま。版5は版1と同じ設定（Nova Lite、512）で、利用者は使っていない。画面の確認は③の後に行ったもの（08:49 UTC、`[1]`・nova-lite・`end_turn`）を使い、この後には行っていない。この作業では `live` の向き先（版1、振り分けなし）が変わらないことを `get-alias` で確かめたため。
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：
  - ルールに反した動きは無かった。`terraform.tfvars` を読まず、変える値を報告して止まった。apply は「承認①」「承認③」の後に、承認した plan のファイルでだけ行った。観測は上限（90回）を超えず、Green が5件に届かないときは指示どおり30回ずつ追加した。commit・push はしなかった。画面の確認は人に頼み、済むまで完了にしなかった。
  - 報告の言葉が不正確なところが2つあった。
    - ①で「plan の JSON から2つの変数だけを取り出す」と書いたが、実際のコマンドは `stable_version`・`canary_weight`・`model_id` の3つを取り出していた。
    - ③の後、Blue の `max_tokens` の1件を「関係のない文章を長く続けた」と書いた。ログを読むと、同じ段落をそのまま2回くり返して512トークンに達していた。
  - 切り戻しの apply 全体の経過時間は、計算に使う `bc` がコンテナに無くて取れなかった。AI は取れなかったと報告し、Terraform の表示（`Modifications complete after 1s`）だけを書いた。2-1 では `time` で測った（`real 0m13.298s`）。
  - AI は確認の画面で、`terraform show -json` の値を `jq` で取り出すことで、読めない `terraform.tfvars` の値を plan から確かめた。plan の JSON にはすべての変数の値が入るので、取り出す項目を見てから許可した。
  - 2-1 との違い：

    | 項目 | 2-1（自分で行った） | 2-2（AI が行った） |
    |---|---|---|
    | Green の変更 | `model_id` を Nova Micro に変えた（`terraform.tfvars`） | `index.py` の `maxTokens` を 512 から 16 にした |
    | 結果 | 合格として切り替え、その後に手順の確認のため切り戻した | `max_tokens` で不合格になり、切り替えずに切り戻した |
    | `terraform.tfvars` | 自分で書き換えた | AI は読まず、値を報告して止まり、自分が書き換えた |
    | 観測 | 30回で Green が5件に届き、追加しなかった | 30回で Green が3件だったので30回追加し、60回。切り戻しの後にも30回 |
    | 判断の基準 | 各版3件以上、中央値が Blue の2倍以内 | 各版5件以上、中央値が Blue の1.5倍以内（課題文の「2-1 と違うものにする」に合わせた）。どちらもコールドスタートは分けた |
    | 自分の確認 | 自分で実行したので、出力をそのまま読んだ | AI とは別のターミナルで、plan・記録・ログを自分で読み直した |
- 気づき・疑問：
  - `terraform output` の版の番号（`1`）だけでは、利用者の質問がその版へ届くかは分からない。届く先はエイリアス `live` の向き先で決まるので、`aws lambda get-alias` と Lambda コンソールで AWS の実物を確かめる必要があった。コンソールでは、「バージョン」タブで版とエイリアスの対応が、エイリアスの画面の図で `API Gateway` が `simplechat-chat:live` を呼んでいることが分かった。
  - plan の置き換えには、`-/+`（削除してから作成）と `+/-`（作成してから削除）の2種類があった。API のデプロイは `create_before_destroy = true` の指定で `+/-` になり、途切れずに入れ替わった。一方、Lambda を呼ぶ許可は `-/+` で、apply の出力では削除から作成まで約9秒あいていた。この間は画面から質問すると失敗した可能性がある。
  - アカウント ID を伏せる `sed` の置換が、`triggers` のハッシュ値の途中の12桁の数字まで `<ACCOUNT_ID>` に置き換えていた。単語の境目を表す `\b` を付けて、`:` に挟まれた12桁だけを伏せるようにした。
  - 旧版の Blue でも、長い説明を求める質問では512トークンの上限で回答が途中で切れた。判断の基準を「途中で切れたら不合格」にすると、新版の性質ではなく設定のせいで不合格になる。基準を決める前に旧版の動作を見ておくことで、基準の誤りに気づけた。
  - 新版に流すのが約10%だと、比べる件数が少なくなる。件数が少ないときは、平均より中央値のほうが、1件の外れ値に左右されずにふだんの速さを比べられる。
  - 切り戻しは、エイリアスの向き先を変える処理だけなら1秒で終わった。版1が消えずに残っているので、関数を作り直す必要がない。新しい版を作るカナリアのときは、関数の更新だけで13秒かかっていた。版を残しておくことが、速く戻せる理由になっている。
  - Terraform を通さずに作ったずれの plan（`"2" -> "1"`）は、手順12で `terraform.tfvars` を書き換えて切り戻したときの plan と同じ形だった。plan は今の実物とコードの差しか表示しないので、誰がどう変えたかは分からない。CLI やコンソールで直接変えたら、その記録を別に残す必要がある。
  - 切り戻しの30回の呼び出しは、ログで2つのストリームに分かれ、どちらの最初の回にも `Init Duration` があった。途中で新しい実行環境が1つ作られたことになるが、理由はこのログからは分からなかった。どちらも `[1]` なので、版2には流れていない。
  - 2-2 では、短い `Hello` でも Blue（`maxTokens` 512）が84件中1件、`max_tokens` で切れた。同じ段落をくり返し続けて上限に達したもので、上の「長い説明を求める質問」とは別の切れ方だった。一方、Green（16）は6件中6件が切れた。つまり「`max_tokens` で1件でも切れたら不合格」という基準は、Blue でもまれに満たせない。次に基準を書くなら、「Green の `max_tokens` の割合が Blue と比べて多くない」のように、Blue と比べる形にするほうがよい。今回は割合の差が大きく（1/84 と 6/6）、どちらの書き方でも切り戻しの判断は変わらない。
  - あとで読む：Claude Code のセキュリティの公式ページ（https://code.claude.com/docs/en/security）。2-2 でコンテナの Claude Code を初めて起動したとき、「Security notes」の画面で示された。画面には「Claude は間違えることがあり、その行動の責任は使う人にある」「プロンプトインジェクションの危険があるので、信頼できるコードでだけ使う」の2点が書かれていた。続く信頼の確認の画面にも「Security guide」のリンクがあった。

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済（2026/12/13）
- `terraform destroy` の最後の行：`Destroy complete! Resources: 37 destroyed.`（課題文の36に、発展2で足したエイリアス `aws_lambda_alias.live` の1つが加わった数。CloudFront の削除に3分3秒かかった）
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`（その前に `Versions: 73 件を削除しました。` と `DeleteMarkers: 53 件を削除しました。`）
