# -*- coding: utf-8 -*-
"""どの子の画面も、開いた直後に Esc で閉じられる（標準 02「ボタンと言葉」。Ver215）。画面を足したら、OPEN にも足す。
名前はすべて架空のもの。"""
import ast
from pathlib import Path

import pytest

from config.profiles import get_profile
from config.settings import Settings
from core.cover_sheet import CoverInput, Sender
from gui import app as ui
from gui.cover_dialog import CoverSheetDialog

OPEN = {
    "CustomProfileDialog": lambda w: ui.CustomProfileDialog(w, get_profile("custom")),
    "OptionsDialog": lambda w: ui.OptionsDialog(w, Settings(), "motfax"),
    "ChoiceDialog": lambda w: ui.ChoiceDialog(w, "VA FAX", "架空の確認です。", [("OK", True, True)], None),
    "CoverSheetDialog": lambda w: CoverSheetDialog(w, CoverInput(), Sender(), list,
                                                   bring_to_front=ui._bring_to_front),
}
# 初回の「お使いの FAX サービスを選んでください」は、閉じると選ぶのをやめることになる（ツールが起動しない）ので、
# うっかり押した Esc では閉じない（2026-12-19 班長了承）
NOT_CLOSED = {"ProfileChoiceDialog": lambda w: ui.ProfileChoiceDialog(w)}


@pytest.fixture
def w(main_window):
    main_window.deiconify()
    main_window.update()
    main_window.focus_force()       # キーの入力先が、後ろの画面にある状態から開く
    main_window.update()
    assert main_window.focus_get() is not None, "キーボードの焦点を得られなかった（ほかの画面を操作中など）"
    yield main_window
    main_window.withdraw()


def _left_after_escape(w, open_dialog):
    """開いた直後に、キーの入力先へ Esc を送る。画面が残っていれば True。"""
    dialog = open_dialog(w)
    try:
        w.update()
        w.focus_get().event_generate("<Escape>")
        w.update()
        return bool(dialog.winfo_exists())
    finally:
        if dialog.winfo_exists():
            dialog.destroy()


def test_every_dialog_is_listed():
    folder = Path(ui.__file__).parent
    found = {node.name for path in folder.rglob("*.py")
             for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
             if isinstance(node, ast.ClassDef) and any(ast.unparse(b) == "tk.Toplevel" for b in node.bases)}
    assert found == set(OPEN) | set(NOT_CLOSED)


@pytest.mark.parametrize("name", OPEN)
def test_escape_closes_dialog_just_opened(w, name):
    assert not _left_after_escape(w, OPEN[name])


@pytest.mark.parametrize("name", NOT_CLOSED)
def test_escape_does_not_close_first_choice(w, name):
    assert _left_after_escape(w, NOT_CLOSED[name])
