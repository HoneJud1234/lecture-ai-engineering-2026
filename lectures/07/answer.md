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

- どこまで進んだか：実装。モデル変更、変更前後の比較、元の設定への復旧、差分がないことの確認、復旧後のアプリ動作確認まで実施した。
- やったこと：基礎では、デプロイしたアプリの動作・公開範囲・構成を確かめ、推論の月額を試算した。実装では、モデル設定の1か所を Nova Lite から Nova Micro に変え、plan の差分を確認してから反映し、同じ質問で前後の回答・トークン数・実行時間を比べた。最後に設定を Nova Lite に戻し、AWS 上の値と `No changes.` を確認した。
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
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：後で行う（予定の時期：2026/12/13）
- `terraform destroy` の最後の行：
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：
