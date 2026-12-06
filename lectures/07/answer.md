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

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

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

- 片付けの状況：後で行う（予定の時期：20026/12/13）
- `terraform destroy` の最後の行：
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：
