"""操作マニュアルを開く処理（manual.py。［ヘルプ］→［操作マニュアルを開く］。2026-12-29 班長指示）の試験。

本物の PDF は開かない（開く所を差し替える）。メニューの並びは test_app.py の test_help_menu_and_about。
"""
import re
import sys
from pathlib import Path
from tkinter import messagebox

import pytest

import manual
from version import FILE_STEM, VERSION_LABEL

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def exe_folder(tmp_path, monkeypatch):
    """配布物の exe から動いている形（tmp_path が、exe のあるフォルダ）。"""
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(tmp_path / f"{FILE_STEM}.exe"))
    (tmp_path / "マニュアル").mkdir()
    return tmp_path


def test_finds_manual_next_to_exe(exe_folder):
    """exe の隣の「マニュアル」フォルダから、今の版のものだけを見つける。"""
    old = exe_folder / "マニュアル" / f"{FILE_STEM}_操作マニュアル_Ver100.pdf"
    old.write_bytes(b"%PDF-")
    assert manual.find() is None
    now = exe_folder / "マニュアル" / f"{FILE_STEM}_操作マニュアル_{VERSION_LABEL}.pdf"
    now.write_bytes(b"%PDF-")
    assert manual.find() == now


def test_name_and_folder_match_the_release():
    """配布物を作るスクリプトが置く場所・名前と、探す場所・名前が同じ（片方だけ変えると、メニューから開けなくなる）。"""
    script = (ROOT / "scripts" / "build_release.py").read_text(encoding="utf-8")
    assert f'stage / "{manual.FOLDER}" / manual.name' in script
    name = re.search(r'"docs" / "manual" / f"([^"]+)"', script).group(1)
    assert name.replace("{FILE_STEM}", FILE_STEM).replace("{version}", VERSION_LABEL) == manual.FILE_NAME


def test_menu_opens_manual(main_window, exe_folder, monkeypatch):
    pdf = exe_folder / "マニュアル" / manual.FILE_NAME
    pdf.write_bytes(b"%PDF-")
    opened = []
    monkeypatch.setattr(manual, "open_file", opened.append)
    main_window._help_menu.invoke(0)
    assert opened == [pdf]


def test_menu_tells_when_manual_is_missing(main_window, exe_folder, monkeypatch):
    shown = []
    monkeypatch.setattr(messagebox, "showwarning", lambda *a, **k: shown.append(a[1]))
    monkeypatch.setattr(manual, "open_file", lambda p: pytest.fail("ないファイルを開こうとした"))
    main_window._help_menu.invoke(0)
    assert len(shown) == 1 and manual.FILE_NAME in shown[0] and "「マニュアル」フォルダ" in shown[0]


def test_menu_tells_when_manual_cannot_be_opened(main_window, exe_folder, monkeypatch):
    """PDF に関連付けたソフトがないときなど。知らせを出し、誤りを型と場所だけで覚える。"""
    (exe_folder / "マニュアル" / manual.FILE_NAME).write_bytes(b"%PDF-")

    def fail(path):
        raise OSError(1155, "関連付けがない", str(path))
    monkeypatch.setattr(manual, "open_file", fail)
    shown = []
    monkeypatch.setattr(messagebox, "showerror", lambda *a, **k: shown.append(a[1]))
    main_window._help_menu.invoke(0)
    assert len(shown) == 1 and "PDF を開くソフト" in shown[0] and str(exe_folder) not in shown[0]
    assert main_window._errors.records[-1]["stage"] == "操作マニュアルを開く"
