variable "aws_region" {
  description = "デプロイ先の AWS リージョン"
  type        = string
  default     = "us-east-1"
}

variable "allowed_account_ids" {
  description = "適用を許可する AWS アカウント ID のリスト。null の場合は制限しない"
  type        = list(string)
  default     = null
}

variable "allowed_emails" {
  description = "ログインできるユーザーのメールアドレスのリスト。ここにないアドレスではサインアップもログインもできない"
  type        = list(string)

  validation {
    condition     = length(var.allowed_emails) > 0
    error_message = "allowed_emails に、ログインに使うメールアドレスを 1 つ以上書いてください。"
  }

  validation {
    condition     = alltrue([for e in var.allowed_emails : can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", e))])
    error_message = "allowed_emails には、メールアドレスの形（例：name@example.ac.jp）で書いてください。"
  }

  validation {
    condition     = alltrue([for e in var.allowed_emails : !endswith(lower(e), "@example.com")])
    error_message = "allowed_emails が例のまま（@example.com）です。自分のメールアドレスに書き換えてください。"
  }

  validation {
    condition     = length(distinct([for e in var.allowed_emails : lower(e)])) == length(var.allowed_emails)
    error_message = "allowed_emails に同じメールアドレスが重複しています。"
  }
}

variable "project_name" {
  description = "リソース名の接頭辞とタグに使うプロジェクト名（英小文字・数字・ハイフン）"
  type        = string
  default     = "simplechat"

  validation {
    condition     = can(regex("^[a-z0-9-]{3,20}$", var.project_name))
    error_message = "project_name は英小文字・数字・ハイフンで 3〜20 文字にしてください。"
  }
}

variable "model_id" {
  description = "Lambda から呼び出す Bedrock のモデル ID（推論プロファイル ID）"
  type        = string
  default     = "us.amazon.nova-lite-v1:0"
}

# 第 7 回の授業のための一時的な仕組み。最終課題などでは利用不可。
# 共有のロールは宿題提出期限のあとに消える。
variable "shared_bedrock_role_arn" {
  description = "このアカウントで Bedrock がまだ使えないときに Lambda が使う、共有の Bedrock のロール（空にすると使わない）"
  type        = string
  default     = "arn:aws:iam::801829805030:role/simplechat-shared-bedrock"
}

variable "lambda_timeout_seconds" {
  description = "チャット用 Lambda のタイムアウト（秒）"
  type        = number
  default     = 30
}

variable "log_retention_days" {
  description = "Lambda のログ（CloudWatch Logs）の保持日数"
  type        = number
  default     = 7
}

# live が主に呼ぶ版の番号（Blue。昇格後は Green）
variable "stable_version" {
  # 変数の説明（terraform plan で値を聞かれたときなどに表示される）
  description = "live の主な実行先。null のときは最新公開版"
  # 版の番号は "1" のような文字列で扱う
  type = string
  # 指定しないときは null（未指定）。初回は最新公開版を使う
  default = null
}

# 最新公開版（Green）へ追加で流す割合
variable "canary_weight" {
  # 変数の説明
  description = "最新公開版へ追加で流す割合。0 以上 1 未満"
  # 0.1 のような小数を受け取る
  type = number
  # 指定しないときは 0（追加の振り分けなし）
  default = 0

  # 値を受け取ったときに確かめる条件
  validation {
    # カナリアの振り分け割合が0以上、かつ1未満であること
    condition = var.canary_weight >= 0 && var.canary_weight < 1
    # 条件を満たさないときに表示する文
    error_message = "canary_weight は 0 以上 1 未満にしてください。"
  }
}
