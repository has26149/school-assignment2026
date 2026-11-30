import json
from pathlib import Path

import streamlit as st

# ------------------------------------------------------------
# Cafe Seat & Outlet Finder
# Streamlit Community Cloud entry point: main.py
# ------------------------------------------------------------

st.set_page_config(
    page_title="카페 자리·콘센트·메뉴 확인",
    page_icon="☕",
    layout="wide",
)

DATA_FILE = Path("cafe_data.json")
GRID_SIZE = 6

CAFE_CONFIG = {
    "스타벅스": {
        "color": "#00704A",
        "light": "#E8F3EE",
        "text": "#FFFFFF",
        "subtitle": "STARBUCKS",
    },
    "할리스 커피": {
        "color": "#B5121B",
        "light": "#FBEAEC",
        "text": "#FFFFFF",
        "subtitle": "HOLLYS",
    },
    "이디야 커피": {
        "color": "#243A73",
        "light": "#E9EDF7",
        "text": "#FFFFFF",
        "subtitle": "EDIYA COFFEE",
    },
    "메가커피": {
        "color": "#F5C400",
        "light": "#FFF8D9",
        "text": "#222222",
        "subtitle": "MEGA MGC COFFEE",
    },
}

DEFAULT_MENUS = {
    "커피": [
        "아메리카노", "카라멜 마키아또", "카푸치노", "바닐라 라떼",
        "바닐라 빈 라떼", "돌체라떼", "카페라떼", "카페모카",
        "초콜릿 모카", "에스프레소", "아포카토",
    ],
    "프라푸치노": [
        "카라멜 프라푸치노", "제주 말차 크림 프라푸치노",
        "초콜릿 크림 칩 프라푸치노", "에스프레소 프라푸치노",
    ],
    "블렌디드": [
        "망고 패션 프루트 블렌디드", "망고 바나나 블렌디드",
        "제주 탄제린 블렌디드", "북한산 레몬 얼 그레이 블렌디드",
    ],
    "티": [
        "녹차", "호지차", "히비스커스 티", "차이 티", "얼 그레이 티",
        "민트 블렌드 티", "유자 민트 티", "자몽 허니 블랙 티",
        "복숭아 아이스 티", "복숭아 핫 티", "말차 티라미수 라떼",
        "밀크 티", "우베 말차 라떼",
    ],
    "브레드": [
        "누텔라 바게트 소금빵", "에그타르트", "잉글리쉬 스콘",
        "글레이즈드 도넛", "찹쌀 꽈배기", "크림치즈 브레드",
    ],
}


def default_data():
    cafes = {}
    # 예시 배치도: 각 카페에 4개의 테이블과 3개의 콘센트 위치를 미리 배치
    sample_tables = {
        "T1": {"row": 1, "col": 1, "available": True},
        "T2": {"row": 1, "col": 4, "available": False},
        "T3": {"row": 4, "col": 1, "available": True},
        "T4": {"row": 4, "col": 4, "available": True},
    }
    sample_outlets = [{"row": 0, "col": 2}, {"row": 3, "col": 5}, {"row": 5, "col": 1}]
    for cafe in CAFE_CONFIG:
        cafes[cafe] = {
            "tables": json.loads(json.dumps(sample_tables)),
            "outlets": json.loads(json.dumps(sample_outlets)),
            "menus": json.loads(json.dumps(DEFAULT_MENUS)),
            "extra_menus": {category: [] for category in DEFAULT_MENUS},
        }
    return cafes


def load_data():
    if not DATA_FILE.exists():
        return default_data()
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            loaded = json.load(file)
        # 새 카페나 메뉴 카테고리가 추가되더라도 기존 저장 데이터와 호환
        base = default_data()
        for cafe_name, cafe_info in base.items():
            if cafe_name not in loaded:
                loaded[cafe_name] = cafe_info
            else:
                for key, value in cafe_info.items():
                    loaded[cafe_name].setdefault(key, value)
                for category, items in DEFAULT_MENUS.items():
                    loaded[cafe_name]["menus"].setdefault(category, items)
                    loaded[cafe_name]["extra_menus"].setdefault(category, [])
        return loaded
    except (json.JSONDecodeError, OSError, TypeError):
        return default_data()


def save_data():
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(st.session_state.cafe_data, file, ensure_ascii=False, indent=2)


def get_admin_password():
    try:
        return str(st.secrets["ADMIN_PASSWORD"])
    except Exception:
        return "change-this-password"


if "cafe_data" not in st.session_state:
    st.session_state.cafe_data = load_data()
if "selected_seat" not in st.session_state:
    st.session_state.selected_seat = None

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
    .cafe-header {
        padding: 1.1rem 1.3rem; border-radius: 14px; margin-bottom: 1rem;
    }
    .seat-legend {font-size: 0.92rem; color: #555; margin: 0.35rem 0 0.8rem;}
    div.stButton > button {min-height: 3.1rem; border-radius: 10px;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("☕ 카페 자리 · 콘센트 · 메뉴 확인")
st.caption("방문 전에 좌석 현황과 콘센트 위치, 판매 메뉴를 확인해 보세요.")

with st.sidebar:
    st.header("카페 선택")
    cafe_name = st.selectbox("확인할 카페", list(CAFE_CONFIG.keys()))
    mode = st.radio("화면", ["소비자 화면", "직원 관리 화면"])
    st.divider()
    st.caption("좌석 정보는 매장 직원이 최신 상태로 갱신해야 정확합니다.")

config = CAFE_CONFIG[cafe_name]
cafe = st.session_state.cafe_data[cafe_name]

st.markdown(
    f"""
    <div class="cafe-header" style="background:{config['color']}; color:{config['text']};">
      <div style="font-size:0.85rem; letter-spacing:2px;">{config['subtitle']}</div>
      <div style="font-size:1.8rem; font-weight:750;">{cafe_name}</div>
    </div>
    """,
    unsafe_allow_html=True,
)


def render_floorplan(editable=False):
    st.subheader("매장 좌석 배치도")
    st.markdown(
        '<div class="seat-legend">🟩 이용 가능　 🟥 이용 중 / 이용 불가　 🔌 콘센트 위치　 '
        '테이블을 누르면 좌석 정보를 확인할 수 있습니다.</div>',
        unsafe_allow_html=True,
    )

    table_at = {}
    for table_id, info in cafe["tables"].items():
        table_at[(int(info["row"]), int(info["col"]))] = table_id
    outlet_at = {(int(item["row"]), int(item["col"])) for item in cafe["outlets"]}

    for row in range(GRID_SIZE):
        cols = st.columns(GRID_SIZE, gap="small")
        for col in range(GRID_SIZE):
            key = (row, col)
            table_id = table_at.get(key)
            has_outlet = key in outlet_at
            with cols[col]:
                if table_id:
                    available = cafe["tables"][table_id]["available"]
                    symbol = "🟩" if available else "🟥"
                    label = f"{symbol}\n{table_id}"
                    if has_outlet:
                        label += "\n🔌"
                    if st.button(label, key=f"{cafe_name}_{'edit' if editable else 'view'}_{row}_{col}", use_container_width=True):
                        if editable:
                            st.session_state[f"manage_table_{cafe_name}"] = table_id
                        else:
                            st.session_state.selected_seat = (cafe_name, table_id)
                    if not editable and st.session_state.selected_seat == (cafe_name, table_id):
                        if available:
                            st.success(f"{table_id}: 현재 이용 가능한 좌석으로 등록되어 있습니다.")
                        else:
                            st.error("자리가 없습니다ㅠㅠ")
                else:
                    label = "🔌" if has_outlet else "·"
                    st.markdown(
                        f'<div style="height:3.1rem; display:flex; align-items:center; '
                        f'justify-content:center; border:1px dashed #d7d7d7; border-radius:10px; '
                        f'color:#888; font-size:1.1rem;">{label}</div>',
                        unsafe_allow_html=True,
                    )


if mode == "소비자 화면":
    available_count = sum(1 for item in cafe["tables"].values() if item["available"])
    total_count = len(cafe["tables"])
    a, b, c = st.columns(3)
    a.metric("이용 가능 테이블", f"{available_count}개")
    b.metric("전체 테이블", f"{total_count}개")
    c.metric("콘센트 위치", f"{len(cafe['outlets'])}곳")

    render_floorplan(editable=False)

    st.divider()
    st.subheader("메뉴")
    st.caption("아래는 기본 메뉴와 매장 직원이 추가한 메뉴입니다. 실제 판매 여부는 매장에 확인해 주세요.")
    for category, default_items in cafe["menus"].items():
        extras = cafe["extra_menus"].get(category, [])
        with st.expander(f"{category} ({len(default_items) + len(extras)}개)", expanded=False):
            st.write(" · ".join(default_items + extras) if default_items or extras else "등록된 메뉴가 없습니다.")

    if st.button("좌석 선택 표시 지우기"):
        st.session_state.selected_seat = None
        st.rerun()

else:
    st.subheader("직원 관리")
    password = st.text_input("직원 비밀번호", type="password", help="배포 전 ADMIN_PASSWORD를 Streamlit Secrets에 설정하세요.")
    if password != get_admin_password():
        st.warning("직원 관리 화면은 비밀번호를 입력해야 사용할 수 있습니다.")
        if get_admin_password() == "change-this-password":
            st.info("현재 기본 비밀번호는 change-this-password 입니다. 배포 전 반드시 변경하세요.")
        st.stop()

    st.success("직원 관리 모드입니다. 변경 후 저장 버튼을 눌러 주세요.")
    render_floorplan(editable=True)

    st.divider()
    st.subheader("테이블 관리")
    table_ids = list(cafe["tables"].keys())
    if table_ids:
        selected_table = st.selectbox(
            "수정할 테이블",
            table_ids,
            key=f"table_select_{cafe_name}",
        )
        table = cafe["tables"][selected_table]
        left, right = st.columns(2)
        with left:
            new_row = st.selectbox("행", list(range(GRID_SIZE)), index=int(table["row"]), key=f"row_{cafe_name}_{selected_table}")
        with right:
            new_col = st.selectbox("열", list(range(GRID_SIZE)), index=int(table["col"]), key=f"col_{cafe_name}_{selected_table}")
        occupied = st.toggle(
            "현재 이용 중 / 이용 불가",
            value=not bool(table["available"]),
            key=f"occupied_{cafe_name}_{selected_table}",
        )
        if st.button("선택한 테이블 정보 적용", type="primary"):
            occupied_cell = any(
                other_id != selected_table
                and int(info["row"]) == new_row
                and int(info["col"]) == new_col
                for other_id, info in cafe["tables"].items()
            )
            if occupied_cell:
                st.error("해당 위치에는 다른 테이블이 이미 있습니다.")
            else:
                table["row"] = new_row
                table["col"] = new_col
                table["available"] = not occupied
                save_data()
                st.success("테이블 정보가 적용되었습니다.")
                st.rerun()

    with st.expander("테이블 추가 / 삭제"):
        new_table_id = st.text_input("새 테이블 이름", placeholder="예: T5")
        r1, c1 = st.columns(2)
        with r1:
            add_row = st.selectbox("새 테이블 행", list(range(GRID_SIZE)), key=f"add_table_row_{cafe_name}")
        with c1:
            add_col = st.selectbox("새 테이블 열", list(range(GRID_SIZE)), key=f"add_table_col_{cafe_name}")
        if st.button("테이블 추가"):
            cell_used = any(int(x["row"]) == add_row and int(x["col"]) == add_col for x in cafe["tables"].values())
            if not new_table_id.strip():
                st.error("테이블 이름을 입력해 주세요.")
            elif new_table_id.strip() in cafe["tables"]:
                st.error("이미 존재하는 테이블 이름입니다.")
            elif cell_used:
                st.error("해당 위치에는 다른 테이블이 있습니다.")
            else:
                cafe["tables"][new_table_id.strip()] = {"row": add_row, "col": add_col, "available": True}
                save_data()
                st.success("테이블을 추가했습니다.")
                st.rerun()

        if table_ids:
            delete_id = st.selectbox("삭제할 테이블", list(cafe["tables"].keys()), key=f"delete_table_{cafe_name}")
            if st.button("선택한 테이블 삭제"):
                del cafe["tables"][delete_id]
                save_data()
                st.success("테이블을 삭제했습니다.")
                st.rerun()

    st.divider()
    st.subheader("콘센트 위치 관리")
    outlet_labels = [
        f"{i + 1}번: {item['row'] + 1}행 {item['col'] + 1}열"
        for i, item in enumerate(cafe["outlets"])
    ]
    if outlet_labels:
        outlet_to_delete = st.selectbox("삭제할 콘센트", outlet_labels, key=f"outlet_delete_{cafe_name}")
        if st.button("선택한 콘센트 삭제"):
            index = outlet_labels.index(outlet_to_delete)
            cafe["outlets"].pop(index)
            save_data()
            st.success("콘센트 위치를 삭제했습니다.")
            st.rerun()

    orow, ocol = st.columns(2)
    with orow:
        outlet_row = st.selectbox("새 콘센트 행", list(range(GRID_SIZE)), key=f"outlet_row_{cafe_name}")
    with ocol:
        outlet_col = st.selectbox("새 콘센트 열", list(range(GRID_SIZE)), key=f"outlet_col_{cafe_name}")
    if st.button("콘센트 위치 추가"):
        if any(int(x["row"]) == outlet_row and int(x["col"]) == outlet_col for x in cafe["outlets"]):
            st.error("이미 콘센트가 등록된 위치입니다.")
        else:
            cafe["outlets"].append({"row": outlet_row, "col": outlet_col})
            save_data()
            st.success("콘센트 위치를 추가했습니다.")
            st.rerun()

    st.divider()
    st.subheader("메뉴 관리")
    st.caption("기본 메뉴는 모든 카페에 공통으로 제공됩니다. 여기서 추가한 메뉴는 현재 선택한 카페에만 등록됩니다.")
    category = st.selectbox("메뉴 분류", list(DEFAULT_MENUS.keys()), key=f"menu_category_{cafe_name}")
    menu_name = st.text_input("추가할 메뉴 이름", key=f"new_menu_{cafe_name}")
    if st.button("메뉴 추가"):
        clean_name = menu_name.strip()
        all_items = cafe["menus"].get(category, []) + cafe["extra_menus"].get(category, [])
        if not clean_name:
            st.error("메뉴 이름을 입력해 주세요.")
        elif clean_name in all_items:
            st.error("이미 등록된 메뉴입니다.")
        else:
            cafe["extra_menus"].setdefault(category, []).append(clean_name)
            save_data()
            st.success(f"'{clean_name}' 메뉴를 {category}에 추가했습니다.")
            st.rerun()

    extras = cafe["extra_menus"].get(category, [])
    if extras:
        remove_menu = st.selectbox("삭제할 추가 메뉴", extras, key=f"remove_menu_{cafe_name}_{category}")
        if st.button("선택한 추가 메뉴 삭제"):
            cafe["extra_menus"][category].remove(remove_menu)
            save_data()
            st.success("추가 메뉴를 삭제했습니다.")
            st.rerun()

    st.divider()
    if st.button("현재 카페 변경 사항 저장", type="primary"):
        save_data()
        st.success("저장했습니다.")
