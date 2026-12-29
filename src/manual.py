# -*- coding: utf-8 -*-
"""操作マニュアル（PDF）を開く（［ヘルプ］→［操作マニュアルを開く］。2026-12-29 班長指示。
VA Document の manual.py と同じ形）。

マニュアルは exe に入れず、配布物の「マニュアル」フォルダにあるもの（scripts\\build_release.py が置き、統合版の
インストーラーも exe と同じフォルダの下に入れる）を、その PC で PDF に関連付けたソフトで開く。今の版のものだけを
開き、ほかの版のものは開かない（画面と説明が食い違うため）。外部とは通信しない。
"""
import os
import subprocess
import sys
from pathlib import Path

from version import APP_NAME, FILE_STEM, VERSION_LABEL

FOLDER = "マニュアル"
# 名前は scripts\generate_manual.py・build_release.py と同じ
FILE_NAME = f"{FILE_STEM}_操作マニュアル_{VERSION_LABEL}.pdf"


def folders():
    """マニュアルを探すフォルダ（先に見る順）。"""
    if getattr(sys, "frozen", False):
        return [Path(sys.executable).resolve().parent / FOLDER]
    # ソースから動かすとき：作業フォルダで作った PDF、配布物の source\ の隣の「マニュアル」
    root = Path(__file__).resolve().parents[1]
    return [root / "docs" / "manual", root.parent / FOLDER]


def find():
    """今の版のマニュアルの場所。ないときは None。"""
    return next((f / FILE_NAME for f in folders() if (f / FILE_NAME).is_file()), None)


def missing_message():
    """マニュアルが見つからないときの文（exe だけをほかの場所に写したときなど）。"""
    if getattr(sys, "frozen", False):
        how = (f"ダウンロードしたファイルの中の「{FOLDER}」フォルダを、{APP_NAME} の実行ファイルと同じフォルダに"
               "置いてください。")
    else:
        how = "python scripts/generate_manual.py で作ることができます。"
    return f"操作マニュアル（{FILE_NAME}）が見つかりません。\n\n{how}"


def open_file(path):
    """PDF を、関連付けたソフトで開く。開けないときは OSError。"""
    if os.name == "nt":
        os.startfile(str(path))
    else:
        try:
            subprocess.run(["open", str(path)], check=True)
        except subprocess.CalledProcessError as e:
            raise OSError(e.returncode, "open") from e
