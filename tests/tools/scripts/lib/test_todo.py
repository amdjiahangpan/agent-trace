from datetime import date

import pytest

from tools.scripts.lib import todo

TODAY = date.today().isoformat()
TODO = """# 待办事项

## 高优先级

- [ ] 高的事 · 🗣️ 口头 · 📅 收录 2026-03-16

## 中优先级

- [ ] 甲 · 📅 收录 2026-03-16
  - 甲的补充
- [ ] 乙 <b>"引号"</b>

## 低优先级

## 其他

- [ ] 不在优先级里的事
"""
DONE = "# 已完成\n\n## 2020-02\n\n---\n\n**提示**: 回顾\n"


@pytest.fixture
def files(tmp_path, monkeypatch):
    skill = tmp_path / "tools/skills/sync/skill/SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("---\nmetadata:\n  hook: todo-change\n---\n", encoding="utf-8")
    for name in ("TODO", "DONE", "CHANGES"):
        monkeypatch.setattr(todo, name, tmp_path / f"{name}.md")
    monkeypatch.setattr(todo, "ROOT", tmp_path)
    todo.TODO.write_bytes(TODO.encode())
    todo.DONE.write_bytes(DONE.encode())
    return tmp_path


def done_line(body: str, prio: str = " · 中优先级") -> str:
    return f"- [x] {body} · ✅ 完成 {TODAY}{prio}"


def test_complete_moves_item_with_its_details_to_current_month(files) -> None:
    todo.complete("- [ ] 甲 · 📅 收录 2026-03-16")

    assert "甲" not in todo.TODO.read_text(encoding="utf-8")
    expected = f"## {TODAY[:7]}\n\n{done_line('甲 · 📅 收录 2026-03-16')}\n  - 甲的补充\n\n## 2020-02"
    assert expected in todo.DONE.read_text(encoding="utf-8")


def test_undo_returns_items_to_their_own_section(files) -> None:
    high, low_details = "高的事 · 🗣️ 口头 · 📅 收录 2026-03-16", "甲 · 📅 收录 2026-03-16"
    todo.complete(f"- [ ] {high}")
    todo.complete(f"- [ ] {low_details}")
    todo.restore(done_line(high, " · 高优先级"))
    todo.restore(done_line(low_details))

    sections = todo.TODO.read_text(encoding="utf-8").split("\n## ")
    assert f"- [ ] {high}\n" in sections[1]
    assert f"- [ ] {low_details}\n  - 甲的补充\n" in sections[2]
    assert "- [x]" not in todo.DONE.read_text(encoding="utf-8")


def test_crlf_file_stays_crlf(files) -> None:
    todo.TODO.write_bytes(TODO.replace("\n", "\r\n").encode())
    todo.complete('- [ ] 乙 <b>"引号"</b>')
    todo.restore(done_line('乙 <b>"引号"</b>'))

    assert todo.TODO.read_bytes() == TODO.replace("\n", "\r\n").encode()


@pytest.mark.parametrize("move, line", [
    (todo.complete, "- [ ] 已经被改过的事"),
    (todo.complete, "## 高优先级"),
    (todo.restore, "- [x] 没有日期的旧记录"),
    (todo.restore, done_line("不存在")),
])
def test_unmatched_line_changes_nothing(files, move, line) -> None:
    with pytest.raises(LookupError):
        move(line)

    assert todo.TODO.read_bytes() == TODO.encode()
    assert todo.DONE.read_bytes() == DONE.encode()


def test_undo_keeps_done_record_when_section_is_gone(files) -> None:
    todo.complete('- [ ] 乙 <b>"引号"</b>')
    todo.TODO.write_text("# 待办\n", encoding="utf-8")
    before = todo.DONE.read_bytes()

    with pytest.raises(LookupError):
        todo.restore(done_line('乙 <b>"引号"</b>'))
    assert todo.DONE.read_bytes() == before


def test_complete_works_without_done_file(files) -> None:
    todo.DONE.unlink()
    todo.complete("- [ ] 不在优先级里的事")

    assert done_line("不在优先级里的事", "") in todo.DONE.read_text(encoding="utf-8").splitlines()


def test_queue_cancels_opposite_actions(files) -> None:
    todo.queue("完成", "甲")
    todo.queue("完成", "乙")
    todo.queue("撤销完成", "甲")
    assert todo.CHANGES.read_text(encoding="utf-8").endswith(" · 完成 · 乙\n")
    assert "甲" not in todo.CHANGES.read_text(encoding="utf-8")

    todo.queue("撤销完成", "乙")
    assert not todo.CHANGES.exists()


def test_queue_is_skipped_without_todo_change_skill(files) -> None:
    (files / "tools/skills/sync/skill/SKILL.md").write_text("---\nname: sync\n---\n", encoding="utf-8")
    todo.queue("完成", "甲")

    assert not todo.CHANGES.exists()
