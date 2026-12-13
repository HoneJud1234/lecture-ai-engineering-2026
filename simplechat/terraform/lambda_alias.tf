# Lambda のエイリアス live を作る（API Gateway はこの名前を呼ぶ）
resource "aws_lambda_alias" "live" {
  # エイリアスの名前
  name = "live"
  # どの関数のエイリアスか（simplechat-chat）
  function_name = aws_lambda_function.chat.function_name
  # 主に呼ぶ版。stable_version が null なら、最新公開版の番号を使う
  function_version = coalesce(var.stable_version, aws_lambda_function.chat.version)

  # routing_config ブロックを、canary_weight が 0 より大きいときだけ 1 個作る
  dynamic "routing_config" {
    # 0 より大きいなら要素 1 個のリスト [1]、そうでなければ空のリスト [] を使う
    for_each = var.canary_weight > 0 ? [1] : []
    # 作るブロックの中身
    content {
      # 追加で振り分ける版と割合の組（例：{ "2" = 0.1 } なら、版2へ約10%）
      additional_version_weights = {
        # キーは最新公開版の番号。丸括弧で、文字列ではなく式として読ませる
        (aws_lambda_function.chat.version) = var.canary_weight
      }
    }
  }

  # 変更前に確かめる条件
  lifecycle {
    # plan の時点で条件を確かめ、満たさなければ止める
    precondition {
      # カナリアを使わない、または安定版が指定されていて最新公開版と異なること
      condition = var.canary_weight == 0 || (var.stable_version != null && var.stable_version != aws_lambda_function.chat.version)
      # 条件を満たさないときに表示する文
      error_message = "canary_weight を 0 より大きくするときは、stable_version に最新より前のバージョンを指定してください。"
    }
  }
}
