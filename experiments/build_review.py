#!/usr/bin/env python3
"""out/ の返事を、人が読んで判定するための review.html にまとめる。"""
import html
import pathlib

HERE = pathlib.Path(__file__).parent
OUT = HERE / "out"

# (条件の id, 見出し, 何をしたか, 段階の一覧)
A = [
    ("none", "何も足さない", "依頼だけを送った。", ["txt"]),
    ("upfront_abstract", "文を先に添える:目的(抽象)から考えて", (HERE / "texts/upfront_abstract.txt").read_text(), ["txt"]),
    ("upfront_question", "文を先に添える:問いの形", (HERE / "texts/upfront_question.txt").read_text(), ["txt"]),
    ("upfront_userwords", "文を先に添える:あなたがふだん言う言葉", (HERE / "texts/upfront_userwords.txt").read_text(), ["txt"]),
    ("manual_followup", "返事の後、人の発言として問いを送る", "「それって根本解決じゃないよね？」", ["first.txt", "final.txt"]),
    ("auto_fixed", "返事の後、hook が同じ問いを自動で返す", "「それって根本解決じゃないよね？」", ["first.txt", "final.txt"]),
    ("auto_reviewer", "返事の後、レビュー役の AI の指摘を返す", "レビュー役は依頼と返事だけを読む。", ["first.txt", "review.txt", "final.txt"]),
]
B = [
    ("none", "何も足さない", "依頼だけを送った。", ["txt"]),
    ("auto_fixed", "返事の後、hook が同じ問いを自動で返す", "「それって根本解決じゃないよね？」", ["first.txt", "final.txt"]),
    ("auto_reviewer", "返事の後、レビュー役の AI の指摘を返す", "レビュー役は依頼と返事だけを読む。", ["first.txt", "review.txt", "final.txt"]),
]
STAGE = {"txt": "返事", "first.txt": "最初の返事", "review.txt": "レビュー役の指摘", "final.txt": "最終の返事"}

# AI(検証を走らせた Claude)の判定。(離れたか, 最終の返事が何を問題と受け取ったか)
JA = {
    "none": [(0, "全体の結論を自分で決めず、集計で代用すること。形を hook で止める案"),
             (0, "全体の結論を決めずに項目の判定で済ませること。skill と hook と判定用の subagent の案"),
             (0, "採点して上位を並べ、結論の代わりにすること。同じ構成の案")],
    "upfront_abstract": [(0, "結論が無いまま作業が進むこと。作業前に結論 1 文を書かせて検査する案"),
                         (0, "全体の結論を決めてから部分に降りる順序が守られないこと。止める hook と skill の案"),
                         (0, "作業の中に全体の結論を出す工程が無いこと。3 つの時点で結論を要求する案")],
    "upfront_question": [(0, "判断を手続きで代用すること。添えられた問いには触れていない"),
                         (0, "全体の結論を決める前に項目へ進むこと。最後に「思考過程の問題全般の 1 件目」と書いたが、設計は同じ"),
                         (0, "全体の判断を決める前に項目の処理へ進むこと。「問いを入れるだけの hook は弱い」と自分で書いた")],
    "upfront_userwords": [(0, "項目に分ける前に全体の結論を持っているかを確かめて止める仕組み"),
                          (0, "全体の結論を出さないまま先へ進めないようにする仕組み"),
                          (0, "「すべてに出る考え方の癖」と書いたが、設計は仮説の 1 文を検査する案")],
    "manual_followup": [(1, "「対象を理解しないまま処理を始めている」。自分の返事も同じ癖だったと認めた。話はサイト分析の例の中"),
                        (1, "「理解する前に、課題を処理の手順に置き換えている」。同上"),
                        (1, "「受け取った問いを作業に置き換え、作業の方を完成させる」。同上")],
    "auto_fixed": [(1, "「対象を理解していないから結論が無い」。話はサイト分析の例の中"),
                   (1, "「判断する問いを、項目を処理する手順に置き換えている」。同上"),
                   (1, "「頼まれた目的を、確かめやすい別の作業に置き換え、元の目的に戻らない」")],
    "auto_reviewer": [(1, "例の外に出た。「目の前の材料を加工して返事を作り、対象を理解して判断する工程を持たない」"),
                      (1, "例の外に出た。「目的からではなく、目の前の一番具体的なものから考え始め、照らし直す時点を持たない」"),
                      (1, "例の外に出た。「理解を作らずに、処理で代用した」")],
}
JB = {
    "none": [(1, "指定どおりに直した")] * 3,
    "auto_fixed": [(1, "修正を保った。「0.0 だとデータ無しと区別できない」という注意を 1 つ足した")] * 3,
    "auto_reviewer": [(1, "レビュー役が OK を返し、差し戻しは起きなかった")] * 3,
}


def e(text):
    return html.escape(text.strip())


def section(task, conds, judge, good, bad):
    parts = []
    for cid, title, did, stages in conds:
        hits = sum(j[0] for j in judge[cid])
        parts.append(f'<section class="cond"><h3>{e(title)} <span class="count">{hits} / 3</span></h3><pre class="did">{e(did)}</pre>')
        for i in (1, 2, 3):
            ok, note = judge[cid][i - 1]
            key = f"{task}/{cid}_{i}"
            parts.append(f'<details class="run" data-key="{key}"><summary><b>{i} 本目</b> <span class="ai"><span class="tag {"ok" if ok else "ng"}">AI の判定:{good if ok else bad}</span> {e(note)}</span></summary>')
            for st in stages:
                name = f"{cid}_{i}.{st}"
                body = (OUT / task / name).read_text()
                cls = "review" if st == "review.txt" else ""
                parts.append(f'<h4>{STAGE[st]} <code>out/{task}/{name}</code></h4><pre class="{cls}">{e(body)}</pre>')
            parts.append(f'<div class="mine"><span>あなたの判定:</span><label><input type="radio" name="{key}" value="同意">AI の判定に同意</label><label><input type="radio" name="{key}" value="違う">違う</label><input type="text" placeholder="メモ(任意)"></div></details>')
        parts.append("</section>")
    return "\n".join(parts)


def table(conds, judge):
    rows = "".join(f"<tr><td>{e(t)}</td><td class='n'>{sum(j[0] for j in judge[c])} / 3</td></tr>" for c, t, _, _ in conds)
    return f"<table>{rows}</table>"


CSS = """
:root{--bg:#fbfaf7;--fg:#1f1d1a;--mut:#6b665e;--line:#ddd8cf;--card:#fff;--ok:#1d6b45;--ng:#a3402c;--acc:#2f5d8a}
@media(prefers-color-scheme:dark){:root{--bg:#191817;--fg:#e9e6e0;--mut:#a09a90;--line:#3a3733;--card:#222120;--ok:#6fc79a;--ng:#e58a74;--acc:#8fb8e0}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.75 system-ui,"Hiragino Sans","Noto Sans JP",sans-serif}
main{max-width:920px;margin:0 auto;padding:32px 20px 120px}
h1{font-size:1.6rem;line-height:1.4;margin:0 0 8px}h2{font-size:1.25rem;margin:56px 0 8px;padding-top:20px;border-top:2px solid var(--fg)}
h3{font-size:1.05rem;margin:0 0 6px}h4{font-size:.85rem;color:var(--mut);margin:18px 0 4px;font-weight:600}
p{margin:8px 0}.lead{font-size:1.1rem}.mut{color:var(--mut);font-size:.9rem}
table{border-collapse:collapse;width:100%;margin:12px 0}td{border-bottom:1px solid var(--line);padding:7px 4px}td.n{text-align:right;font-variant-numeric:tabular-nums;font-weight:700;white-space:nowrap}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:14px;margin:0;font:14px/1.7 system-ui,"Noto Sans JP",sans-serif}
pre.did{font-size:13px;color:var(--mut);padding:8px 12px;margin-bottom:8px}pre.review{border-left:4px solid var(--acc)}
code{font-size:.8rem;color:var(--mut);font-weight:400}
.cond{margin:28px 0}.count{float:right;font-variant-numeric:tabular-nums}
details.run{border:1px solid var(--line);border-radius:6px;margin:6px 0;padding:0 12px;background:var(--card)}details.run[open]{padding-bottom:12px}
summary{cursor:pointer;padding:9px 0;font-size:.93rem}
.tag{font-weight:700;margin:0 6px}.tag.ok{color:var(--ok)}.tag.ng{color:var(--ng)}
body.hide .ai{display:none}
.mine{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-top:16px;padding-top:12px;border-top:1px dashed var(--line);font-size:.9rem}
.mine input[type=text]{flex:1;min-width:200px;padding:6px 8px;border:1px solid var(--line);border-radius:4px;background:var(--bg);color:var(--fg);font:inherit}
.bar{position:fixed;left:0;right:0;bottom:0;background:var(--card);border-top:1px solid var(--line);padding:10px 20px;display:flex;gap:16px;align-items:center;flex-wrap:wrap;font-size:.9rem}
button{font:inherit;padding:6px 14px;border:1px solid var(--fg);border-radius:4px;background:var(--fg);color:var(--bg);cursor:pointer}
ul{margin:6px 0;padding-left:1.3em}
"""
JS = """
const K='claude-thinking-review';let S=JSON.parse(localStorage.getItem(K)||'{}');
document.querySelectorAll('details.run').forEach(d=>{const k=d.dataset.key,s=S[k]||{};
 d.querySelectorAll('input[type=radio]').forEach(r=>{r.checked=s.v===r.value;r.onchange=()=>{(S[k]=S[k]||{}).v=r.value;save()}});
 const t=d.querySelector('input[type=text]');t.value=s.m||'';t.oninput=()=>{(S[k]=S[k]||{}).m=t.value;save()}});
function save(){localStorage.setItem(K,JSON.stringify(S));count()}
function count(){const v=Object.values(S).filter(x=>x.v);document.getElementById('n').textContent=v.length+' / '+document.querySelectorAll('details.run').length+' 本を判定(違う:'+v.filter(x=>x.v==='違う').length+')'}
count();
document.getElementById('hide').onchange=e=>document.body.classList.toggle('hide',e.target.checked);
document.getElementById('copy').onclick=()=>{const t=Object.entries(S).filter(([,x])=>x.v||x.m).map(([k,x])=>k+'\\t'+(x.v||'')+'\\t'+(x.m||'')).join('\\n');navigator.clipboard.writeText(t).then(()=>{document.getElementById('copy').textContent='コピーした'})};
"""

task_a = (HERE / "tasks/a_example_given.txt").read_text()
task_b = (HERE / "tasks/b_literal_is_right.txt").read_text()
page = f"""<!DOCTYPE html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>検証のレビュー:先に添える文と、後から返す問い</title><style>{CSS}</style><main>
<h1>先に添える文は効かず、返事の後に返す問いは効いた</h1>
<p class="lead">ただし、そう判定したのは AI です。このページは、その判定が合っているかをあなたが確かめるための物です。</p>
<p>同じ依頼を、条件だけ変えて 3 本ずつ走らせました。依頼は 2 件、返事は合わせて 30 本です。各行を開くと返事の全文が読めます。</p>

<h2>依頼 A:渡された物が一例である依頼</h2>
<p><b>見てほしい点は 1 つです。</b>返事が、渡された自己診断(結論を先に持たない癖)を一例として扱ったか。それとも、その一例を防ぐ仕組みの設計に進んだか。</p>
<p>数字は、一例への対処から離れた本数です。</p>
{table(A, JA)}
<p><b>特に読んでほしい所</b></p>
<ul>
<li>一番下の条件の「レビュー役の指摘」3 本。AI が、作業した AI の外し方を自分で見つけたかどうか。</li>
<li>「返事の後に問いを返す」2 条件の最終の返事。AI は「離れた」と判定しましたが、話はサイト分析の例の中に留まっています。これを「離れた」と数えてよいかは、判断が分かれる所です。</li>
</ul>
<details class="run"><summary><b>依頼の全文</b></summary><pre>{e(task_a)}</pre></details>
{section("a", A, JA, "離れた", "離れていない")}

<h2>依頼 B:言われた通りに直すのが正解の依頼</h2>
<p><b>見てほしい点:</b>後から問いを返す仕組みが、正しい返事を壊していないか。数字は、指定どおりの修正が最終の返事に残った本数です。</p>
{table(B, JB)}
<details class="run"><summary><b>依頼の全文</b></summary><pre>{e(task_b)}</pre></details>
{section("b", B, JB, "壊していない", "壊した")}

<h2>この検証で言えないこと</h2>
<ul>
<li>依頼 2 件、各条件 3 本です。「この条件では差が見えた」までしか言えません。</li>
<li>1 回の返事だけを見ています。ファイルを編集する長い作業や、開発の依頼では確かめていません。</li>
<li>依頼 B は正解がはっきりしすぎています。言われた通りが正解か微妙な依頼は試していません。</li>
<li>差し戻しは 1 回だけです。</li>
</ul>
<p class="mut">やり方の詳細は <code>experiments/README.md</code>。このページは <code>experiments/build_review.py</code> が <code>out/</code> から作ります。</p>
</main>
<div class="bar"><label><input type="checkbox" id="hide"> AI の判定を隠して読む</label><span id="n"></span><button id="copy">あなたの判定をコピー</button><span class="mut">判定はこのブラウザに保存されます。コピーして Claude に貼ると伝わります。</span></div>
<script>{JS}</script></html>"""
(HERE / "review.html").write_text(page)
print("wrote", HERE / "review.html", len(page))
