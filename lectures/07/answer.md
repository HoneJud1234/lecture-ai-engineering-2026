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

- どこまで進んだか：基礎
- やったこと：デプロイしたアプリの動作・公開範囲・構成を確かめ、推論の月額を試算した。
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
  - 自分：画面での質問、ログ、ログイン前の `401`、`terraform state list` の結果、料金ページの Nova Lite の単価を確かめた。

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

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：
- plan の差分（最後の行と、変わるリソース）：
- 変更の前後の結果（同じ質問での違い）：
- 戻し方と、戻した結果：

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

- 片付けの状況：済 / 後で行う（予定の時期：　　）
- `terraform destroy` の最後の行：
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：
