#!/usr/bin/env bash
# 第7回 宿題・発展2：エイリアス live を決まった回数呼び、動いた版とアプリの statusCode を数えるスクリプト
#
# 使い方（リポジトリのどこで実行してもよい）：
#   bash lectures/07/adv2_observe.sh <記録フォルダ名> [呼ぶ回数]
# 例：
#   bash lectures/07/adv2_observe.sh batch1      # カナリア中（手順9）
#   bash lectures/07/adv2_observe.sh promote     # Green へ切り替えた後（手順11）
#   bash lectures/07/adv2_observe.sh rollback    # Blue へ切り戻した後（手順12）
#
# 記録は lectures/07/.log/adv2/<記録フォルダ名>/ に置く（.gitignore の対象で、Git には入らない）。
# AWS の設定は変えない。Lambda を呼ぶだけなので、Bedrock の呼び出しの料金が回数分かかる。

# 未定義の変数を使ったら止める
set -u

# 1つ目の引数（記録フォルダ名）がなければ、使い方を表示して止める
if [ $# -lt 1 ]; then
    # 使い方を標準エラー出力に表示する
    echo "使い方: bash $0 <記録フォルダ名（batch1・promote・rollback など）> [呼ぶ回数（既定 30）]" >&2
    # 引数の誤りとして終了コード 2 で止める
    exit 2
fi

# 記録フォルダ名（例: promote）
NAME="$1"
# 呼ぶ回数。2つ目の引数がなければ 30
COUNT="${2:-30}"
# リポジトリの最上位のパス（例: /workspaces/aie-exercises-2026）
ROOT="$(git rev-parse --show-toplevel)"
# 記録を置くフォルダ（例: .../lectures/07/.log/adv2/promote）
BATCH="$ROOT/lectures/07/.log/adv2/$NAME"
# Lambda の関数名。terraform output から読む（例: simplechat-chat）
FN="$(terraform -chdir="$ROOT/simplechat/terraform" output -raw chat_lambda_function_name)"

# 関数名を読めなかった場合
if [ -z "$FN" ]; then
    # 原因を表示する
    echo "関数名を terraform output から読めませんでした。simplechat/terraform で terraform output を確かめてください。" >&2
    # 終了コード 1 で止める
    exit 1
fi

# 記録フォルダを作る（すでにあれば何もしない）
mkdir -p "$BATCH"
# 観測を始めた時刻を UTC で控える（ログをこの時刻から読むため）
date -u +%Y-%m-%dT%H:%M:%S > "$BATCH/start.txt"
# API Gateway が Lambda に渡す形に合わせた質問データ（Hello）を書き込む
printf '%s' '{"body":"{\"message\":\"Hello\",\"conversationHistory\":[]}"}' > "$BATCH/request.json"

# これから何をするかを表示する
echo "関数 ${FN}:live を ${COUNT} 回呼びます。記録先: $BATCH"

# AWS CLI の呼び出しが失敗した回数
FAILED=0
# 1〜COUNT の番号ごとに、1件ずつ応答を待って live を呼ぶ
for i in $(seq 1 "$COUNT"); do
    # 関数の返り値を response-番号.json、呼び出し情報を meta-番号.json に保存する
    if ! aws lambda invoke --function-name "${FN}:live" \
        --cli-binary-format raw-in-base64-out \
        --payload "file://$BATCH/request.json" \
        "$BATCH/response-$i.json" > "$BATCH/meta-$i.json"; then
        # 失敗した回数を1増やす
        FAILED=$((FAILED + 1))
        # どの番号で失敗したかを表示する
        echo "  ${i} 回目の呼び出しが失敗しました（AWS CLI のエラー）" >&2
    fi
# COUNT 回の繰り返しの終わり
done

# 集計の見出しを表示する
echo "== 版ごとの件数（件数 版 アプリの statusCode）"
# 各呼び出しの「動いた版 アプリの statusCode」を1行ずつ出し、同じ組の件数を数える
for i in $(seq 1 "$COUNT"); do
    # meta から ExecutedVersion の値（例: 2）を取り出す
    v=$(grep -o '"ExecutedVersion": "[^"]*"' "$BATCH/meta-$i.json" | cut -d'"' -f4)
    # response から statusCode の値（例: 200）を取り出す
    s=$(grep -o '"statusCode": *[0-9]*' "$BATCH/response-$i.json" 2>/dev/null | grep -o '[0-9]*$')
    # 「版2 status=200」の形で1行出す
    printf '版%s status=%s\n' "$v" "$s"
# COUNT 行を並べ替え、同じ行の件数を数える
done | sort | uniq -c

# 実行エラーの見出しを表示する
echo "== Lambda が実行エラー（FunctionError）を報告した呼び出し"
# FunctionError を含む meta ファイルの名前を表示する。なければ「なし」と表示する
grep -l '"FunctionError"' "$BATCH"/meta-*.json || echo "なし"

# AWS CLI の失敗の見出しと件数を表示する
echo "== AWS CLI の呼び出しの失敗: ${FAILED} 件"
