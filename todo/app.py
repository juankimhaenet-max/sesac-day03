import calendar
from datetime import date
import sqlite3

import streamlit as st


st.set_page_config(page_title="할 일", page_icon="📅", layout="wide")
DB_PATH = __file__.replace("\\", "/").rsplit("/", 1)[0] + "/todos.db"


def execute(sql, parameters=()):
    connection = sqlite3.connect(DB_PATH)
    try:
        connection.row_factory = sqlite3.Row
        with connection:
            return connection.execute(sql, parameters).fetchall()
    finally:
        connection.close()


execute("""CREATE TABLE IF NOT EXISTS todos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    due_date TEXT NOT NULL,
    completed INTEGER NOT NULL DEFAULT 0
)""")

today = date.today()
if "selected" not in st.session_state:
    st.session_state.selected = today
    st.session_state.month = today.replace(day=1)
    st.session_state.new_due = today


def select_day(value):
    st.session_state.selected = value
    st.session_state.month = value.replace(day=1)
    st.session_state.new_due = value


def change_month(offset):
    month = st.session_state.month
    index = month.year * 12 + month.month - 1 + offset
    if 12 <= index <= 9999 * 12 - 1:
        st.session_state.month = date(index // 12, index % 12 + 1, 1)


def add_todo():
    title = st.session_state.new_title.strip()
    st.session_state.empty_title = not title
    if title:
        due = st.session_state.new_due
        execute("INSERT INTO todos (title, due_date) VALUES (?, ?)",
                (title, due.isoformat()))
        select_day(due)
        st.session_state.new_title = ""
        st.session_state.view = "전체"


def toggle_todo(todo_id):
    execute("UPDATE todos SET completed = ? WHERE id = ?",
            (int(st.session_state[f"done_{todo_id}"]), todo_id))


def escaped(value):
    for character in "\\`*_{}[]<>()#+-.!|~":
        value = value.replace(character, "\\" + character)
    return value


@st.dialog("할 일 수정")
def edit_todo(todo):
    todo_id = todo["id"]
    title = st.text_input("할 일 제목", value=todo["title"], key=f"edit_title_{todo_id}")
    due = st.date_input("마감 날짜", value=date.fromisoformat(todo["due_date"]),
                        key=f"edit_due_{todo_id}")
    save, cancel = st.columns(2)
    if save.button("저장", key=f"save_{todo_id}", type="primary", width="stretch"):
        if not title.strip():
            st.warning("할 일 제목을 적어 주세요.")
        else:
            execute("UPDATE todos SET title = ?, due_date = ? WHERE id = ?",
                    (title.strip(), due.isoformat(), todo_id))
            select_day(due)
            st.session_state.view = "전체"
            st.rerun()
    if cancel.button("취소", key=f"cancel_edit_{todo_id}", width="stretch"):
        st.rerun()


@st.dialog("할 일 삭제")
def delete_todo(todo):
    st.write("이 할 일을 삭제할까요?")
    st.text(todo["title"])
    confirm, cancel = st.columns(2)
    if confirm.button("삭제", key=f"confirm_delete_{todo['id']}", type="primary", width="stretch"):
        execute("DELETE FROM todos WHERE id = ?", (todo["id"],))
        st.rerun()
    if cancel.button("취소", key=f"cancel_delete_{todo['id']}", width="stretch"):
        st.rerun()


st.markdown("""<style>
    .block-container {max-width:1500px; padding-top:3.5rem;}
    h1 {font-size:3rem !important; margin-bottom:1rem !important;}
    button {border-radius:9px !important; min-height:42px;}
    [data-testid="stButton"] button p {
        white-space:pre-wrap !important; overflow:visible !important;
        text-overflow:clip !important; overflow-wrap:anywhere;
    }
    [data-testid="stCheckbox"] label p {
        white-space:normal !important; overflow-wrap:anywhere;
    }
    [data-testid="stCheckbox"]:has(input:checked) label p {color:#77746b;}
    .st-key-calendar [data-testid="stButton"] button {min-height:76px;}
    .st-key-calendar [data-testid="stHorizontalBlock"] {gap:0.65rem;}
    [data-testid="stText"] {white-space:pre-wrap; overflow-wrap:anywhere;}
</style>""", unsafe_allow_html=True)

st.title("할 일")
title_column, due_column, add_column = st.columns([6, 2.4, 1.2], vertical_alignment="bottom")
title_column.text_input("할 일 제목", key="new_title", placeholder="예: 3일차 실습 자료 미리 읽기")
due_column.date_input("마감 날짜", key="new_due")
add_column.button("추가", key="add", type="primary", on_click=add_todo, width="stretch")
if st.session_state.get("empty_title"):
    st.warning("할 일 제목을 적어 주세요.")

st.write("")
calendar_column, list_column = st.columns([1.5, 1], gap="large")
with calendar_column, st.container(key="calendar"):
    previous, heading, following, current = st.columns([1.2, 1.9, 1.2, 0.9], vertical_alignment="center")
    previous.button("‹ 이전 달", key="previous_month", on_click=change_month, args=(-1,), width="stretch")
    month = st.session_state.month
    heading.markdown(f"### {month.year}년 {month.month}월")
    following.button("다음 달 ›", key="next_month", on_click=change_month, args=(1,), width="stretch")
    current.button("오늘", key="today", on_click=select_day, args=(today,), width="stretch")
    counts = {row["due_date"]: row["count"] for row in execute(
        "SELECT due_date, COUNT(*) AS count FROM todos WHERE due_date LIKE ? GROUP BY due_date",
        (f"{month.year:04d}-{month.month:02d}-%",))}
    for column, weekday in zip(st.columns(7), "일월화수목금토"):
        column.markdown(f"<div style='text-align:center;font-weight:700'>{weekday}</div>", unsafe_allow_html=True)
    for week in calendar.Calendar(firstweekday=6).monthdayscalendar(month.year, month.month):
        for column, day in zip(st.columns(7), week):
            if not day:
                column.empty()
                continue
            value = date(month.year, month.month, day)
            label = str(day)
            if value == today:
                label += "\n오늘"
            if counts.get(value.isoformat()):
                label += f"\n{counts[value.isoformat()]}개"
            column.button(label, key=f"day_{value.isoformat()}", width="stretch",
                          type="primary" if value == st.session_state.selected else "secondary",
                          on_click=select_day, args=(value,))

with list_column:
    selected = st.session_state.selected
    weekday = "월화수목금토일"[selected.weekday()]
    st.subheader(f"{selected.month}월 {selected.day}일({weekday}) 할 일")
    todos = execute("SELECT * FROM todos WHERE due_date = ? ORDER BY id", (selected.isoformat(),))
    completed = sum(todo["completed"] for todo in todos)
    st.write(f"완료 {completed}개 / 전체 {len(todos)}개")
    view = st.radio("보기", ["전체", "진행 중", "완료"], key="view", horizontal=True)
    visible = [todo for todo in todos if view == "전체" or bool(todo["completed"]) == (view == "완료")]
    if not todos:
        st.info("이 날짜에는 할 일이 없습니다.")
    elif not visible:
        st.info("진행 중인 할 일이 없습니다." if view == "진행 중" else "완료한 할 일이 없습니다.")
    for todo in visible:
        task, edit, delete = st.columns([5, 1.2, 1.2], vertical_alignment="center")
        label = escaped(todo["title"])
        if todo["completed"]:
            label = f"~~{label}~~"
        task.checkbox(label, value=bool(todo["completed"]), key=f"done_{todo['id']}",
                      on_change=toggle_todo, args=(todo["id"],))
        if edit.button("수정", key=f"edit_{todo['id']}", width="stretch"):
            st.session_state.pop(f"edit_title_{todo['id']}", None)
            st.session_state.pop(f"edit_due_{todo['id']}", None)
            edit_todo(todo)
        if delete.button("삭제", key=f"delete_{todo['id']}", width="stretch"):
            delete_todo(todo)
