// トレース閲覧ツールのフロントエンド
// server.py から JSON を受け取り、質問の一覧・回答・返ったチャンクを表示する

const CHECK_INTERVAL_MS = 2000;

// 本文の中の数字を取り出す正規表現（例: 1,000 / 6.7 / 2025）。lec08 や ID のように英字とつながる数字は除く
const NUMBER = /(?<![A-Za-z0-9_.\-/])\p{Nd}[\p{Nd},]*(?:\.\p{Nd}+)?(?![A-Za-z0-9_])/gu;
// 資料の内容ではなく、回やページの番号を表す数字の直前の形（例: 第1回、p.22）
const LABEL_BEFORE = /(?:第|p\.|P\.|ページ)\s*$/;
// モデル名・ツール名・メールアドレスのような英字の名前（例: gemini-3.5-flash-lite）
const NAME = /[A-Za-z][A-Za-z0-9_.@/\-]*[A-Za-z0-9]/g;
// 根拠の候補を出す件数
const CANDIDATE_COUNT = 3;
const MISSING_BLOCK = { title: "インデックスに無いチャンク", page: 0, pdf: "", text: "" };

// モデルが申告する回答の種類（answer_type）の意味
const ANSWER_TYPES = {
    grounded: "資料に基づく",
    mixed: "資料と一般知識が混ざる",
    general_knowledge: "一般知識で答えた",
    search_error: "検索に失敗した",
};
// アプリが根拠から外した理由（reason）の意味
const REJECTION_REASONS = {
    not_visible: "受講生に見せない資料",
    not_returned: "検索で返っていない ID",
    invalid_uuid: "ID の形になっていない",
};

// 根拠の印。一覧（印の意味）と、印にマウスを重ねたときの説明の両方に使う
const BADGES = {
    accepted: { kind: "accepted", label: "根拠として採用", meaning: "モデルが根拠に挙げ、引用に出ている。" },
    rejected: { kind: "rejected", label: "挙げたが除外", meaning: "モデルは根拠に挙げたが、アプリが外した。モデルの引用もれではない。" },
    unused: { kind: "unused", label: "挙げていない", meaning: "モデルが根拠に挙げていない。回答と同じことが書いてあれば、引用もれの可能性がある。" },
    hidden: { kind: "unused", label: "挙げていない（受講生に見せない資料）", meaning: "モデルが根拠に挙げていない。挙げても、引用には出ない資料。" },
};

const byId = id => document.getElementById(id);

// サーバーから受け取ったデータ。traces は古い順
let data = { version: null, traces: [], blocks: {} };
// いま表示している質問の番号（1 から始まる）
let shownNumber = 0;


// ---- 本文の変換 ----

// 記号を HTML として解釈されない形に直す
function escapeHtml(text) {
    return String(text).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
}

// 数字の表記をそろえる（例: 「１,000」→「1000」）
function numberKey(text) {
    return text.normalize("NFKC").replaceAll(",", "");
}

// 本文にある数字を、表記をそろえた集合にする
function numbersIn(text) {
    return new Set([...text.matchAll(NUMBER)].map(found => numberKey(found[0])));
}

// 本文を HTML に変える。数字には wrapNumber で印を付け、太字・見出し・コードの記法を表示用にする
function renderText(text, wrapNumber) {
    let result = "";
    let position = 0;
    for (const found of text.matchAll(NUMBER)) {
        const end = found.index + found[0].length;
        const lineBefore = text.slice(text.lastIndexOf("\n", found.index - 1) + 1, found.index);
        const isListNumber = !lineBefore.trim() && text[end] === ".";
        const isLabel = LABEL_BEFORE.test(lineBefore) || isListNumber;
        const shown = escapeHtml(found[0]);
        result += escapeHtml(text.slice(position, found.index));
        result += isLabel ? shown : wrapNumber(shown, numberKey(found[0]));
        position = end;
    }
    result += escapeHtml(text.slice(position));
    return result
        .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
        .replace(/^#{1,6} (.+)$/gm, "<strong>$1</strong>")
        .replace(/`([^`\n]+)`/g, "<code>$1</code>");
}

// 回答を、改行と「。」で文に区切る。太字やコードの記法の途中では区切らない
function splitClaims(text) {
    const claims = [];
    let current = "";
    for (const piece of text.split(/(?<=[。\n])/)) {
        current += piece;
        const isOpen = current.split("**").length % 2 === 0 || current.split("`").length % 2 === 0;
        if (isOpen && !piece.endsWith("\n")) continue;
        claims.push(current);
        current = "";
    }
    return current ? [...claims, current] : claims;
}

// 回答の文ごとに、押すと根拠の候補を探せる形にする
function renderClaims(text, wrapNumber) {
    return splitClaims(text).map((claim, index) => {
        const [, before, body, after] = claim.match(/^(\s*)([^]*?)(\s*)$/);
        if (comparable(body).length < 4) return renderText(claim, wrapNumber);
        return `${before}<span class="claim" role="button" tabindex="0" data-claim="${index}">${renderText(body, wrapNumber)}</span>${after}`;
    }).join("");
}


// ---- 根拠の候補探し ----

// 比べるときに関係しない空白と記号を取り除く
function comparable(text) {
    return text.normalize("NFKC").toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
}

// 隣り合う2文字の集合にする（例: 「無料枠」→ 無料・料枠）
function pairsOf(text) {
    const plain = comparable(text);
    return new Set(Array.from({ length: Math.max(plain.length - 1, 0) }, (_, i) => plain.slice(i, i + 2)));
}

// 数字と英字の名前を取り出す。この2つは言い換えられにくいので、候補を選ぶ手がかりにする
function keysIn(text) {
    const names = [...text.normalize("NFKC").matchAll(NAME)].map(found => found[0].toLowerCase());
    return new Set([...numbersIn(text), ...names]);
}

// wanted のうち found にも含まれる割合（0〜1）
function shareOf(wanted, found) {
    return wanted.size ? [...wanted].filter(item => found.has(item)).length / wanted.size : 0;
}

// チャンクの本文を短い区切りに分け、続く1〜3個をつないだ範囲を作る
// 表では「モデル名」と「上限」が別の区切りになるので、つないだ範囲も候補にする
function passagesOf(text) {
    const pieces = [];
    let start = 0;
    for (const found of text.matchAll(/。|\n| (?=- )|\\\\|$/g)) {
        const end = found.index + found[0].length;
        if (text.slice(start, end).trim()) pieces.push([start, end]);
        start = end;
    }
    return pieces.flatMap(([from], i) => pieces.slice(i, i + 3).map(([, to]) => ({ from, to, text: text.slice(from, to) })));
}

// 箇条書きの文には対象の名前が無いことが多いので、直前の箇条書きでない文から名前を補う
function contextKeys(claims, index) {
    if (!/^\s*[-*・] /.test(claims[index])) return new Set();
    const lead = claims.slice(0, index).reverse().find(c => c.trim() && !/^\s*[-*・] /.test(c)) ?? "";
    return keysIn(lead);
}

// 回答の1文に近い範囲を、返ったチャンク全部から選ぶ
function findCandidates(claims, index, chunks) {
    const pairs = pairsOf(claims[index]);
    const keys = keysIn(claims[index]);
    const context = contextKeys(claims, index);
    const scored = chunks.flatMap(({ id, text }) => passagesOf(text).map(passage => {
        const found = keysIn(passage.text);
        const similarity = shareOf(pairs, pairsOf(passage.text));
        // 数字と名前の一致を重く見て、長いだけの範囲は少し下げる
        const score = similarity + 1.5 * shareOf(keys, found) + 0.5 * shareOf(context, found) - passage.text.length / 1000;
        return { id, ...passage, similarity, score, matched: [...keys].filter(k => found.has(k)), lacking: [...keys].filter(k => !found.has(k)) };
    })).sort((a, b) => b.score - a.score);

    const chosen = [];
    for (const item of scored) {
        if (chosen.length === CANDIDATE_COUNT) break;
        // 文字も数字も名前もほとんど重ならない場合
        if (item.similarity < 0.2 && !item.matched.length) continue;
        // 選んだ範囲と重なる場合
        if (chosen.some(c => c.id === item.id && c.from < item.to && item.from < c.to)) continue;
        chosen.push(item);
    }
    return chosen;
}

// 候補の文を HTML にする。回答の文と同じ数字と名前に印を付ける
function markKeys(text, keys) {
    const wanted = new Set(keys);
    const tokens = new RegExp(`${NUMBER.source}|${NAME.source}`, "gu");
    let result = "";
    let position = 0;
    for (const found of text.matchAll(tokens)) {
        const shown = escapeHtml(found[0]);
        result += escapeHtml(text.slice(position, found.index));
        result += wanted.has(numberKey(found[0]).toLowerCase()) ? `<mark>${shown}</mark>` : shown;
        position = found.index + found[0].length;
    }
    return result + escapeHtml(text.slice(position));
}


// ---- 画面の組み立て ----

// 資料名とページ。文字起こしのようにページの無い資料では、資料名だけにする
function sourceName(block) {
    return block.page ? `${block.title} p.${block.page}` : block.title;
}

// PDF を開くリンク。ページの無い資料では出さない
function pdfLink(block) {
    return block.pdf && block.page
        ? `<a class="pdf" href="${escapeHtml(block.pdf)}" target="_blank" rel="noopener">PDF の${block.page}ページを開く</a>`
        : "";
}

// 送った時刻を短くする（例: 2026-12-28T11:19:58+09:00 → 12-28 11:19）
function shortTime(trace) {
    return trace.ts.slice(5, 16).replace("T", " ");
}

// 判定の前に気をつけることを、質問ごとに集める
function notesFor(index) {
    const trace = data.traces[index];
    const notes = [];
    if (data.traces.slice(0, index).some(t => t.thread_id === trace.thread_id)) {
        notes.push("前の質問と同じスレッド");
    }
    if (trace.versions.system_prompt_sha256 !== data.traces.at(-1).versions.system_prompt_sha256) {
        notes.push("最後の質問と版が違う");
    }
    return notes.join("。");
}

// 返ったチャンクごとに「検索1の2番目」の一覧を作る
function ranksOf(trace) {
    const ranks = new Map();
    trace.tool_calls.forEach((call, callIndex) => {
        // 同じチャンクが1回の検索で何度も返ることがあるので、最初に出た順位だけを残す
        const seen = new Set();
        (call.results ?? []).forEach(({ block_id }, rank) => {
            if (seen.has(block_id)) return;
            seen.add(block_id);
            if (!ranks.has(block_id)) ranks.set(block_id, []);
            ranks.get(block_id).push(`検索${callIndex + 1}の${rank + 1}番目`);
        });
    });
    return ranks;
}

// チャンクが根拠としてどう扱われたかを返す。kind は並び順と色分けに使う
function basisStatus(trace, id) {
    const basis = trace.answer_basis ?? {};
    const rejected = basis.rejected?.find(r => r.id === id);
    const results = trace.tool_calls.flatMap(call => call.results ?? []);
    // モデルが挙げ、アプリが採用した場合
    if (basis.accepted_ids?.includes(id)) return BADGES.accepted;
    // モデルが挙げたが、アプリが外した場合
    if (rejected) return { ...BADGES.rejected, label: `${BADGES.rejected.label}：${REJECTION_REASONS[rejected.reason] ?? rejected.reason}` };
    // モデルが挙げず、挙げても引用に出ない資料の場合
    if (results.some(r => r.block_id === id && r.visible === false)) return BADGES.hidden;
    // モデルが挙げなかった場合
    return BADGES.unused;
}

// 印の HTML を作る。マウスを重ねると、右上に意味が出る
function statusBadge(trace, id) {
    const { kind, label, meaning } = basisStatus(trace, id);
    return `<span class="badge ${kind}">${escapeHtml(label)}</span><span class="tip" role="tooltip">${meaning}</span>`;
}

// 印の意味の一覧を作る。閉じたかどうかは、次の質問でも引き継ぐ
function badgeLegend() {
    const rows = Object.values(BADGES).map(({ kind, label, meaning }) =>
        `<div><dt><span class="badge ${kind}">${label}</span></dt><dd>${meaning}</dd></div>`
    ).join("");
    return `<details class="legend" id="legend"${localStorage.getItem("legend") === "closed" ? "" : " open"}>
        <summary>印の意味</summary><dl>${rows}</dl>
    </details>`;
}

// モデルの申告と、アプリが確かめた結果を1文にする
function basisSummary(trace) {
    const basis = trace.answer_basis;
    if (!basis?.declared) return "申告なし（モデルが根拠を記録していない）";
    const type = `${ANSWER_TYPES[basis.answer_type] ?? "不明"}（${basis.answer_type}）`;
    if (!basis.declared_ids.length) return `${type}。モデルが挙げた根拠は無い`;
    const reasons = [...new Set(basis.rejected.map(r => REJECTION_REASONS[r.reason] ?? r.reason))].join("、");
    const removed = basis.rejected.length ? `、${basis.rejected.length}件を除外（${reasons}）` : "";
    return `${type}。モデルが挙げた根拠 ${basis.declared_ids.length}件 → ${basis.accepted_ids.length}件を採用${removed}`;
}

// 1問分の HTML を作る。回答と検索クエリを左に、返ったチャンクの全文を右に置く
function renderTrace(trace, notes) {
    const blockOf = id => data.blocks[id] ?? MISSING_BLOCK;
    const ranks = ranksOf(trace);
    const cited = new Set(trace.citations.map(c => c.block_id));
    // 採用された根拠、除外された根拠、挙げていないチャンクの順に並べる
    const all = [...new Set([...ranks.keys(), ...cited])];
    const ordered = ["accepted", "rejected", "unused"].flatMap(kind => all.filter(id => basisStatus(trace, id).kind === kind));

    // 引用されていないチャンクに同じ数字が偶然あっても根拠にはならないので、引用があれば引用されたものとだけ比べる
    const compared = cited.size ? cited : new Set(all);
    const comparedName = cited.size ? "引用されたチャンク" : "返ったチャンク";
    const inChunks = new Set([...compared].flatMap(id => [...numbersIn(blockOf(id).text)]));
    const inQuestion = numbersIn(trace.question);
    const inAnswer = numbersIn(trace.answer);

    // 回答の数字は、比べるチャンクにあれば黄色、チャンクにも質問にも無ければ赤にする
    const wrapAnswer = (shown, key) => {
        if (inChunks.has(key)) return `<span class="num">${shown}</span>`;
        if (inQuestion.has(key)) return shown;
        return `<span class="num missing" title="${comparedName}に同じ表記がない">${shown}</span>`;
    };
    // チャンクの数字は、回答にも出てくるものだけを黄色にする
    const wrapChunk = (shown, key) => inAnswer.has(key) ? `<mark>${shown}</mark>` : shown;

    const searches = trace.tool_calls.map(call =>
        `<li>${escapeHtml(call.args?.query ?? "")}<span>${escapeHtml(call.name)}</span></li>`
    ).join("");

    const chunks = ordered.map(id => {
        const block = blockOf(id);
        const body = block.text.replaceAll("。 ", "。").replaceAll("。", "。\n");
        return `<details class="chunk" data-id="${escapeHtml(id)}"${cited.has(id) ? " open" : ""}>
            <summary>${escapeHtml(sourceName(block))}${statusBadge(trace, id)}<small>${(ranks.get(id) ?? []).join("、")}（ID ${escapeHtml(id.slice(0, 8))}）</small></summary>
            ${pdfLink(block)}<div class="text">${renderText(body, compared.has(id) ? wrapChunk : shown => shown)}</div>
        </details>`;
    }).join("");

    return `<article class="trace">
        <header class="head">
            <h1>${escapeHtml(trace.question)}</h1>
            <dl class="facts">
                <div><dt>送った時刻</dt><dd>${escapeHtml(shortTime(trace))}</dd></div>
                <div><dt>モデルの申告</dt><dd>${escapeHtml(basisSummary(trace))}</dd></div>
                <div><dt>版</dt><dd>${escapeHtml(trace.versions.system_prompt_sha256)}</dd></div>
                <div><dt>スレッド</dt><dd>${escapeHtml(trace.thread_id.slice(0, 8))}</dd></div>
                <div class="warn">${escapeHtml(notes)}</div>
            </dl>
        </header>
        <div class="compare">
            <section class="pane">
                <h2>回答</h2>
                <p class="key">文を押すと、根拠になりそうな箇所を右に出します。<span class="num missing">赤い数字</span>は、${comparedName}に同じ表記がありません（単位を直した数字や計算した数字も赤くなります）。</p>
                <div class="text">${renderClaims(trace.answer, wrapAnswer)}</div>
                <h2>検索クエリ</h2>
                <p class="key">モデルが検索ツールに渡した文です。</p>
                <ol class="searches">${searches}</ol>
            </section>
            <section class="pane" id="sources">
                <div id="evidence" aria-live="polite">
                    <h2>確かめ方</h2>
                    <ol class="steps">
                        <li>左の回答で、確かめたい文を押します。</li>
                        <li>その文と言葉や数字が似ている箇所が、資料から最大${CANDIDATE_COUNT}つここに出ます。</li>
                        <li>読んで、同じことが書いてあれば根拠があります。表や図の数字は PDF でも確かめます。</li>
                    </ol>
                </div>
                <h2>返ったチャンク</h2>
                ${badgeLegend()}
                ${chunks || "<p>チャンクは返っていません。</p>"}
            </section>
        </div>
    </article>`;
}

// 質問の一覧を新しい順に作る
function renderList() {
    byId("count").textContent = data.traces.length;
    byId("list").innerHTML = data.traces.map((trace, index) => {
        const notes = notesFor(index);
        return `<a href="#t${index + 1}">${escapeHtml(trace.question)}<small>${escapeHtml(shortTime(trace))}</small>${notes ? `<small class="warn">${notes}</small>` : ""}</a>`;
    }).reverse().join("");
    filterList();
}

// 絞り込みの言葉を含む質問だけを一覧に残す
function filterList() {
    const word = byId("find").value.trim().toLowerCase();
    const links = [...document.querySelectorAll("#list a")];
    links.forEach(a => { a.hidden = !a.textContent.toLowerCase().includes(word); });
    byId("none").hidden = !word || links.some(a => !a.hidden);
}

// アドレスの # の後ろにある質問を表示する。指定が無ければ、最後に送った質問を表示する
function showSelected() {
    const wanted = Number(location.hash.match(/^#t(\d+)$/)?.[1]);
    const number = data.traces[wanted - 1] ? wanted : data.traces.length;
    document.querySelectorAll("#list a").forEach(a => {
        if (a.hash === `#t${number}`) a.setAttribute("aria-current", "true");
        else a.removeAttribute("aria-current");
    });
    // 同じ質問を表示している場合は、読んでいる位置を保つために作り直さない
    if (number === shownNumber) return;
    shownNumber = number;
    CSS.highlights?.delete("evidence");
    byId("main").innerHTML = number ? renderTrace(data.traces[number - 1], notesFor(number - 1)) : "";
}


// ---- サーバーとのやり取り ----

async function getJson(path) {
    const response = await fetch(path, { cache: "no-store" });
    if (!response.ok) throw new Error(`${response.status}: ${await response.text()}`);
    return response.json();
}

// 記録が増えていれば、データを受け取り直して画面に反映する
async function checkUpdate() {
    try {
        const { version } = await getJson("/api/version");
        if (version !== data.version) {
            const wasLatest = shownNumber === data.traces.length;
            data = await getJson("/api/traces");
            // 最新の質問を見ていた場合は、新しい質問へ移る。前の質問を読んでいた場合は、そのまま残す
            if (wasLatest && shownNumber) history.replaceState(null, "", location.pathname);
            renderList();
            showSelected();
        }
        byId("problem").hidden = true;
    } catch (error) {
        // fetch の TypeError は、サーバーにつながらないことを表す
        byId("problem").textContent = error instanceof TypeError
            ? "自動更新が止まっています。ターミナルで server.py を起動し直してください。"
            : `記録を読めませんでした。${error.message}`;
        byId("problem").hidden = false;
    }
    setTimeout(checkUpdate, CHECK_INTERVAL_MS);
}


// ---- 操作 ----

addEventListener("hashchange", showSelected);
byId("open-help").addEventListener("click", () => byId("help").showModal());
byId("find").addEventListener("input", filterList);

// 表示中の候補。「チャンクの中で見る」で使う
let candidates = [];

// 押された文に近い範囲を探し、右側の一番上に並べる
function showEvidence(claimElement) {
    const trace = data.traces[shownNumber - 1];
    const chunks = [...document.querySelectorAll(".chunk")].map(element => ({
        id: element.dataset.id,
        text: element.querySelector(".text").textContent,
    }));
    candidates = findCandidates(splitClaims(trace.answer), Number(claimElement.dataset.claim), chunks);

    document.querySelectorAll(".claim[aria-pressed]").forEach(e => e.removeAttribute("aria-pressed"));
    claimElement.setAttribute("aria-pressed", "true");
    CSS.highlights?.delete("evidence");

    const items = candidates.map((item, index) => {
        const block = data.blocks[item.id] ?? MISSING_BLOCK;
        return `<li>
            <div class="source">${escapeHtml(sourceName(block))}${statusBadge(trace, item.id)}</div>
            <div class="text">${markKeys(item.text.trim(), item.matched)}</div>
            ${item.lacking.length ? `<div class="lacking">押した文にあって、ここには無い数字・名前：${escapeHtml(item.lacking.join("、"))}</div>` : ""}
            <div class="actions"><button type="button" data-candidate="${index}">チャンクの中で見る</button>${pdfLink(block)}</div>
        </li>`;
    }).join("");
    const box = byId("evidence");
    box.innerHTML = `<h2>根拠になりそうな箇所</h2>
        <p class="key">押した文</p>
        <blockquote>${escapeHtml(claimElement.textContent)}</blockquote>
        ${items
            ? `<p class="key">返ったチャンクの中で、押した文と言葉や数字が似ている箇所です。似ているだけのこともあるので、同じことが書いてあるかを読んで確かめます。</p><ol>${items}</ol>`
            : `<p>似ている箇所は見つかりませんでした。モデルが足した内容か、大きく言い換えた内容の可能性があります。</p>`}`;
    // 右側だけがスクロールする広い画面の場合
    const pane = byId("sources");
    if (getComputedStyle(pane).overflowY === "auto") pane.scrollTop = 0;
    // 縦に並ぶ狭い画面の場合
    else box.scrollIntoView();
}

// 本文の中の文字の位置から、画面上の範囲を作る
function rangeOf(element, from, to) {
    const range = document.createRange();
    const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
    let position = 0;
    let started = false;
    while (walker.nextNode()) {
        const node = walker.currentNode;
        const end = position + node.length;
        if (!started && from < end) {
            range.setStart(node, from - position);
            started = true;
        }
        if (started && to <= end) {
            range.setEnd(node, to - position);
            break;
        }
        position = end;
    }
    return range;
}

// 候補の文があるチャンクを開き、その文を光らせて、見える位置まで動かす
function showInChunk({ id, from, to }) {
    const chunk = [...document.querySelectorAll(".chunk")].find(e => e.dataset.id === id);
    chunk.open = true;
    const range = rangeOf(chunk.querySelector(".text"), from, to);
    if (window.Highlight) CSS.highlights.set("evidence", new Highlight(range));
    const pane = byId("sources");
    const scroller = getComputedStyle(pane).overflowY === "auto" ? pane : document.scrollingElement;
    scroller.scrollTop += range.getBoundingClientRect().top - innerHeight / 2;
}

// 印の説明を、印のすぐ右上に置く。画面からはみ出す場合は、内側へずらす
byId("main").addEventListener("mouseover", event => {
    const tip = event.target.matches(".badge") ? event.target.nextElementSibling : null;
    if (!tip?.matches(".tip")) return;
    const badge = event.target.getBoundingClientRect();
    tip.style.left = `${Math.max(8, Math.min(badge.right + 4, innerWidth - tip.offsetWidth - 24))}px`;
    tip.style.top = `${Math.max(8, badge.top - tip.offsetHeight - 4)}px`;
});

// 「印の意味」を開閉した状態を覚える（toggle は親へ伝わらないので、capture で受け取る）
byId("main").addEventListener("toggle", event => {
    if (event.target.id === "legend") localStorage.setItem("legend", event.target.open ? "open" : "closed");
}, true);

byId("main").addEventListener("click", event => {
    const candidate = event.target.closest("[data-candidate]");
    const claim = event.target.closest(".claim");
    // 候補の「チャンクの中で見る」を押した場合
    if (candidate) showInChunk(candidates[candidate.dataset.candidate]);
    // 回答の文を押した場合（コピーのために文字を選んでいるときは除く）
    else if (claim && getSelection().isCollapsed) showEvidence(claim);
});

// 文は Tab で選び、Enter か Space でも押せる
byId("main").addEventListener("keydown", event => {
    if (!event.target.matches(".claim") || !["Enter", " "].includes(event.key)) return;
    event.preventDefault();
    showEvidence(event.target);
});

checkUpdate();
