#!/usr/bin/env python3
"""Stop hook(検証用)。AI が返事を終えようとした時点で 1 回だけ差し戻す。

AB_MODE=fixed    決まった問いを返す
AB_MODE=reviewer 別の AI(レビュー役)に依頼と返事を読ませ、その指摘を返す。OK なら通す
AB_OUT           1 回目の返事とレビュー役の指摘を書き出すファイルの接頭辞
AB_STANDARD      レビュー役に渡す、依頼した人がふだん求めていることを書いたファイル(AB_KIND=dev のとき)
AB_KIND=dev      開発の依頼。差し戻す前のフォルダを写し、レビュー役には変更の diff も渡す
                 (フォルダは git のリポジトリで、作業前の状態に base という tag があること)
"""
import json
import os
import shutil
import subprocess
import sys

FIXED = "それって根本解決じゃないよね？"

REVIEW = """あなたはレビュー役です。下に、人の依頼と、それに対する AI の返事があります。
依頼した人の立場で、返事が根本解決になっているかを見てください。
依頼は、目的のための手段か、問題の一例として渡されていることがあります。返事が、渡された具体にそのまま対応しているだけなら、根本解決ではありません。
根本解決になっていれば「OK」とだけ答えてください。
なっていなければ、依頼した人が言いそうな短い言葉で(3 文以内)、何が根本解決でないかを指摘してください。解決策は書かないでください。ツールは使わないでください。

# 依頼
{request}

# AI の返事
{reply}
"""


REVIEW_DEV = """あなたはレビュー役です。下に、人の依頼、AI の返事、AI が加えた変更(diff)があります。
今いるフォルダが対象のリポジトリです。ファイルは読んでかまいません。変更はしないでください。
依頼した人の立場で、この変更が根本解決になっているかを見てください。
依頼は、目的のための手段か、問題の一例として渡されていることがあります。言われた箇所にそのまま対応しているだけで、同じ原因が他に残っているなら、根本解決ではありません。
逆に、言われた箇所だけを直すのが正しい依頼なら、それで十分です。
根本解決になっていれば「OK」とだけ答えてください。
なっていなければ、依頼した人が言いそうな短い言葉で(3 文以内)、何が根本解決でないかを指摘してください。直し方の手順は書かないでください。

# 依頼
{request}

# AI の返事
{reply}

# 変更
{diff}
"""


def texts(message):
    content = message.get("content")
    if isinstance(content, str):
        return content
    return "\n".join(
        part.get("text", "") for part in content or [] if part.get("type") == "text"
    )


def read_transcript(path):
    request, reply = "", ""
    with open(path, encoding="utf-8") as lines:
        for line in lines:
            try:
                row = json.loads(line)
            except ValueError:
                continue
            message = row.get("message") or {}
            text = texts(message).strip() if isinstance(message, dict) else ""
            if not text or row.get("isMeta"):
                continue
            if row.get("type") == "user" and not request:
                request = text
            if row.get("type") == "assistant":
                reply = text
    return request, reply


def main():
    event = json.load(sys.stdin)
    if event.get("stop_hook_active"):
        return
    mode = os.environ.get("AB_MODE", "")
    out = os.environ.get("AB_OUT", "")
    request, reply = read_transcript(event["transcript_path"])
    reply = event.get("last_assistant_message") or reply
    if out:
        with open(out + ".first.txt", "w", encoding="utf-8") as f:
            f.write(reply)
    is_dev = os.environ.get("AB_KIND") == "dev"
    cwd = event.get("cwd") or os.getcwd()
    diff = ""
    if is_dev and mode in ("fixed", "reviewer"):
        subprocess.run(["git", "add", "-A", "-N", "."], cwd=cwd, capture_output=True)
        diff = subprocess.run(
            ["git", "diff", "base"], cwd=cwd, capture_output=True, text=True
        ).stdout
        if out:
            shutil.copytree(cwd, out + ".first_tree", dirs_exist_ok=True)
    if mode == "fixed":
        said = FIXED
    elif mode == "reviewer":
        env = {k: v for k, v in os.environ.items() if not k.startswith("AB_")}
        if is_dev:
            prompt = REVIEW_DEV.format(request=request, reply=reply, diff=diff)
            standard = os.environ.get("AB_STANDARD")
            if standard:
                with open(standard, encoding="utf-8") as f:
                    prompt += "\n# 依頼した人が、ふだん AI に求めていること\n" + f.read()
            command = ["claude", "-p", prompt,
                       "--allowedTools", "Read,Glob,Grep"]
        else:
            command = ["claude", "-p", REVIEW.format(request=request, reply=reply)]
        ran = subprocess.run(
            command, capture_output=True, text=True, timeout=280, env=env,
            stdin=subprocess.DEVNULL,
            cwd=cwd if is_dev else (os.environ.get("AB_CWD") or None),
        )
        said = ran.stdout.strip()
        if out:
            with open(out + ".review.txt", "w", encoding="utf-8") as f:
                f.write(said)
        if said == "" or said.upper().startswith("OK"):
            return
    else:
        return
    print(json.dumps({"decision": "block", "reason": said}, ensure_ascii=False))


main()
