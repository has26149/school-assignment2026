import json
from pathlib import Path
from typing import Any

import streamlit as st

# ------------------------------------------------------------
# Cafe Seat, Outlet & Menu Finder
# Streamlit Community Cloud entry point: main.py
# ------------------------------------------------------------

st.set_page_config(
    page_title="카페 자리·메뉴·콘센트 찾기",
    page_icon="☕",
    layout="wide",
)

DATA_FILE = Path(__file__).with_name("cafe_data.json")
ROWS = 6
COLS = 6

DEFAULT_MENUS = {
    "커피": [
        "아메리카노", "카라멜 마키아또", "카푸치노", "바닐라 라떼",
        "바닐라 빈 라떼", "돌체 라떼", "카페 라떼", "카페모카",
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

BRANDS = {
    "스타벅스": {
        "color": "#00704A", "light": "#EAF4EF", "text": "#FFFFFF",
        "logo": "https://commons.wikimedia.org/wiki/Special:FilePath/Starbucks_coffee_wordmark.png",
        "subtitle": "STARBUCKS",
    },
    "할리스(HOLLYS) 커피": {
        "color": "#C8102E", "light": "#FFF0F1", "text": "#FFFFFF",
        "logo": "https://www.hollys.co.kr/websrc/images/hollysIs/2021_BI.png",
        "subtitle": "HOLLYS",
    },
    "이디야 커피": {
        "color": "#153B65", "light": "#EEF3F8", "text": "#FFFFFF",
        "logo": "https://commons.wikimedia.org/wiki/Special:FilePath/Ediya_Coffee_logo.gif",
        "subtitle": "EDIYA COFFEE",
    },
    "메가커피": {
        "color": "#F5C400", "light": "#FFF9DF", "text": "#242424",
        "logo": "https://commons.wikimedia.org/wiki/Special:FilePath/Mega_MGC_Coffee_logo.png",
        "subtitle": "MEGA MGC COFFEE",
    },
}

DEFAULT_CAFES = {
    name: {"tables": {}, "outlets": [], "menus": {}}
    for name in BRANDS
}


def fresh_default_menus() -> dict[str, list[str]]:
    return {category: items.copy() for category, items in DEFAULT_MENUS.items()}


def normalize_cafe(cafe: dict[str, Any]) -> dict[str, Any]:
    cafe.setdefault("tables", {})
    cafe.setdefault("outlets", [])
    cafe.setdefault("menus", {})
    # Older saved data may not contain menu information.
    for category, items in DEFAULT_MENUS.items():
        cafe["menus"].setdefault(category, [])
        cafe["menus"][category] = list(dict.fromkeys(
            items + cafe["menus"][category]
        ))
    return cafe


def load_data() -> dict[str, Any]:
    data: dict[str, Any] = {}
    if DATA_FILE.exists():
        try:
            with DATA_FILE.open("r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                data = loaded
        except (json.JSONDecodeError, OSError):
            data = {}

    # Ensure the four requested franchise cafes are present.
    for name, default in DEFAULT_CAFES.items():
        if name not in data:
            data[name] = json.loads(json.dumps(default))
    for name in list(data):
        data[name] = normalize_cafe(data[name])
    return data


def save_data(data: dict[str, Any]) -> None:
    temp_file = DATA_FILE.with_suffix(".tmp")
    with temp_file.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    temp_file.replace(DATA_FILE)


if "cafes" not in st.session_state:
    st.session_state.cafes = load_data()
if "selected_table" not in st.session_state:
    st.session_state.selected_table = None
if "admin_unlocked" not in st.session_state:
    st.session_state.admin_unlocked = False


def persist() -> None:
    save_data(st.session_state.cafes)


def brand_for(cafe_name: str) -> dict[str, str]:
    return BRANDS.get(cafe_name, {
        "color": "#6B6258", "light": "#F4F1ED", "text": "#FFFFFF",
        "logo": "", "subtitle": cafe_name.upper(),
    })


def apply_brand(cafe_name: str) -> dict[str, str]:
    brand = brand_for(cafe_name)
    st.markdown(
        f"""
        <style>
        .brand-banner {{
            background: {brand['light']};
            border-top: 7px solid {brand['color']};
            border-radius: 14px;
            padding: 18px 22px;
            margin: 8px 0 18px 0;
        }}
        .brand-name {{
            color: {brand['color']};
            font-size: 1.55rem;
            font-weight: 800;
            letter-spacing: .02em;
            margin: 0;
        }}
        .brand-sub {{
            color: #625D57;
            font-size: .78rem;
            letter-spacing: .12em;
            margin-top: 3px;
        }}
        div.stButton > button[kind="primary"] {{
            background-color: {brand['color']};
            border-color: {brand['color']};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    return brand


def render_brand_header(cafe_name: str) -> None:
    brand = apply_brand(cafe_name)
    left, right = st.columns([1, 3], vertical_alignment="center")
    with left:
        if brand["logo"]:
            try:
                st.image(brand["logo"], use_container_width=True)
            except Exception:
                st.markdown(f"**{brand['subtitle']}**")
        else:
            st.markdown(f"**{brand['subtitle']}**")
    with right:
        st.markdown(
            f"""<div class="brand-banner">
            <p class="brand-name">{cafe_name}</p>
            <p class="brand-sub">SEAT · MENU · OUTLET GUIDE</p>
            </div>""",
            unsafe_allow_html=True,
        )


def render_menus(cafe: dict[str, Any]) -> None:
    st.markdown("#### 메뉴")
    menus = cafe.get("menus", {})
    menu_cols = st.columns(2)
    categories = list(DEFAULT_MENUS.keys())
    for idx, category in enumerate(categories):
        with menu_cols[idx % 2]:
            items = menus.get(category, DEFAULT_MENUS[category])
            with st.expander(f"{category} ({len(items)}개)", expanded=(idx == 0)):
                if items:
                    for item in items:
                        st.markdown(f"- {item}")
                else:
                    st.caption("등록된 메뉴가 없습니다.")


def render_floor_plan(cafe_name: str, cafe: dict[str, Any], admin: bool = False) -> None:
    tables = cafe.get("tables", {})
    outlets = cafe.get("outlets", [])
    st.caption("🪑 좌석/테이블   ⚡ 콘센트   🟢 이용 가능   🔴 이용 중")
    st.caption("좌석을 누르면 해당 좌석의 이용 상태를 확인할 수 있어요.")

    for r in range(1, ROWS + 1):
        cells = st.columns(COLS, gap="small")
        for c in range(1, COLS + 1):
            with cells[c - 1]:
                table_items = [
                    (table_id, info) for table_id, info in tables.items()
                    if info.get("row") == r and info.get("col") == c
                ]
                has_outlet = any(
                    outlet.get("row") == r and outlet.get("col") == c
                    for outlet in outlets
                )

                if table_items:
                    table_id, info = table_items[0]
                    occupied = bool(info.get("occupied", False))
                    status = "🔴 이용 중" if occupied else "🟢 이용 가능"
                    label = f"🪑 {table_id}" + (" ⚡" if has_outlet else "") + f"\n{status}"
                    clicked = st.button(
                        label,
                        key=f"{'admin' if admin else 'guest'}_{cafe_name}_{table_id}_{r}_{c}",
                        use_container_width=True,
                        type="primary" if occupied else "secondary",
                    )
                    if clicked and not admin:
                        st.session_state.selected_table = (cafe_name, table_id)
                    if not admin and st.session_state.selected_table == (cafe_name, table_id):
                        if occupied:
                            st.error("자리가 없습니다ㅠㅠ", icon="❌")
                        else:
                            st.success("이 자리는 이용할 수 있어요!", icon="✅")
                elif has_outlet:
                    st.markdown(
                        "<div style='height:68px;display:flex;align-items:center;"
                        "justify-content:center;border:1px dashed #D6A84F;"
                        "border-radius:10px;background:#FFF8E8;font-size:25px;'>⚡</div>",
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        "<div style='height:68px;border:1px solid #E8E8E8;"
                        "border-radius:10px;background:#FAFAFA;'></div>",
                        unsafe_allow_html=True,
                    )


st.title("☕ 카페 자리·메뉴·콘센트 찾기")
st.write("방문하기 전에 카페의 좌석 현황, 메뉴와 콘센트 위치를 확인해 보세요.")

cafes = st.session_state.cafes
tab_customer, tab_staff = st.tabs(["🙋 소비자 화면", "🧑‍💼 직원 관리 화면"])

with tab_customer:
    st.subheader("카페 선택")
    cafe_names = list(cafes.keys())
    if cafe_names:
        selected_cafe = st.selectbox(
            "확인할 카페를 선택하세요.", cafe_names, key="customer_cafe_select"
        )
        cafe = cafes[selected_cafe]
        render_brand_header(selected_cafe)

        available_count = sum(
            1 for info in cafe.get("tables", {}).values()
            if not info.get("occupied", False)
        )
        occupied_count = len(cafe.get("tables", {})) - available_count
        m1, m2, m3 = st.columns(3)
        m1.metric("전체 테이블", len(cafe.get("tables", {})))
        m2.metric("이용 가능", available_count)
        m3.metric("이용 중", occupied_count)

        left, right = st.columns([1.4, 1])
        with left:
            st.markdown("#### 매장 좌석 배치도")
            render_floor_plan(selected_cafe, cafe, admin=False)
            st.caption("※ 배치도는 직원이 입력한 정보를 바탕으로 표시됩니다.")
        with right:
            render_menus(cafe)
    else:
        st.info("등록된 카페가 없습니다.")

with tab_staff:
    st.subheader("매장 정보 관리")
    try:
        required_password = st.secrets.get("ADMIN_PASSWORD", "")
    except Exception:
        required_password = ""
    if required_password:
        if not st.session_state.admin_unlocked:
            with st.form("admin_login"):
                password = st.text_input("직원 비밀번호", type="password")
                login = st.form_submit_button("로그인")
                if login:
                    if password == required_password:
                        st.session_state.admin_unlocked = True
                        st.rerun()
                    else:
                        st.error("비밀번호가 올바르지 않습니다.")
            st.info("직원 비밀번호는 Streamlit Cloud의 App settings → Secrets에 ADMIN_PASSWORD로 설정하세요.")
            st.stop()
    else:
        st.warning("직원 관리 화면을 보호하려면 Streamlit Cloud Secrets에 ADMIN_PASSWORD를 설정하세요.")

    if st.button("직원 로그아웃"):
        st.session_state.admin_unlocked = False
        st.rerun()

    with st.expander("➕ 새 카페 추가", expanded=False):
        with st.form("add_cafe_form"):
            new_cafe = st.text_input("카페 이름", placeholder="예: 햇살 카페")
            add_cafe = st.form_submit_button("카페 추가")
            if add_cafe:
                name = new_cafe.strip()
                if not name:
                    st.error("카페 이름을 입력해 주세요.")
                elif name in st.session_state.cafes:
                    st.error("이미 등록된 카페입니다.")
                else:
                    st.session_state.cafes[name] = {
                        "tables": {}, "outlets": [], "menus": fresh_default_menus()
                    }
                    persist()
                    st.success(f"'{name}' 카페를 추가했습니다.")
                    st.rerun()

    if st.session_state.cafes:
        staff_cafe = st.selectbox(
            "관리할 카페", list(st.session_state.cafes.keys()), key="staff_cafe_select"
        )
        cafe = st.session_state.cafes[staff_cafe]
        staff_brand = brand_for(staff_cafe)
        st.markdown(
            f"<div style='padding:10px 14px;border-left:6px solid {staff_brand['color']};"
            f"background:{staff_brand['light']};border-radius:8px;margin:8px 0 16px;'>"
            f"<b>{staff_cafe}</b> 관리 중</div>",
            unsafe_allow_html=True,
        )

        st.markdown("#### 1. 메뉴 추가")
        with st.form("add_menu_form"):
            menu_category = st.selectbox("메뉴 분류", list(DEFAULT_MENUS.keys()))
            menu_name = st.text_input("추가할 메뉴 이름", placeholder="예: 디카페인 아메리카노")
            add_menu = st.form_submit_button("메뉴 추가")
            if add_menu:
                item = menu_name.strip()
                if not item:
                    st.error("메뉴 이름을 입력해 주세요.")
                elif item in cafe["menus"].setdefault(menu_category, []):
                    st.error("이미 등록된 메뉴입니다.")
                else:
                    cafe["menus"][menu_category].append(item)
                    persist()
                    st.success(f"'{item}' 메뉴를 추가했습니다.")
                    st.rerun()

        with st.expander("추가 메뉴 삭제"):
            custom_items = [
                (category, item)
                for category, items in cafe.get("menus", {}).items()
                for item in items if item not in DEFAULT_MENUS.get(category, [])
            ]
            if custom_items:
                choice = st.selectbox(
                    "삭제할 추가 메뉴",
                    custom_items,
                    format_func=lambda x: f"{x[0]} · {x[1]}",
                    key="delete_custom_menu",
                )
                if st.button("선택한 추가 메뉴 삭제"):
                    cafe["menus"][choice[0]].remove(choice[1])
                    persist()
                    st.success("추가 메뉴를 삭제했습니다.")
                    st.rerun()
            else:
                st.caption("직원이 추가한 메뉴가 없습니다.")

        st.divider()
        st.markdown("#### 2. 테이블 등록")
        with st.form("add_table_form"):
            a, b, c = st.columns(3)
            table_id = a.text_input("테이블 이름", placeholder="예: T6")
            table_row = b.number_input("세로 위치 (1~6)", min_value=1, max_value=ROWS, value=1)
            table_col = c.number_input("가로 위치 (1~6)", min_value=1, max_value=COLS, value=1)
            add_table = st.form_submit_button("테이블 추가")
            if add_table:
                table_id = table_id.strip()
                if not table_id:
                    st.error("테이블 이름을 입력해 주세요.")
                elif table_id in cafe["tables"]:
                    st.error("이미 존재하는 테이블 이름입니다.")
                elif any(t.get("row") == table_row and t.get("col") == table_col
                         for t in cafe["tables"].values()):
                    st.error("해당 위치에 이미 테이블이 있습니다.")
                else:
                    cafe["tables"][table_id] = {
                        "row": int(table_row), "col": int(table_col), "occupied": False
                    }
                    persist()
                    st.success(f"{table_id} 테이블을 추가했습니다.")
                    st.rerun()

        st.markdown("#### 3. 테이블 이용 상태 변경")
        if cafe["tables"]:
            table_ids = list(cafe["tables"].keys())
            chosen_table = st.selectbox("테이블 선택", table_ids, key="status_table_select")
            current = bool(cafe["tables"][chosen_table].get("occupied", False))
            new_status = st.radio(
                "현재 상태", ["이용 가능", "이용 중"],
                index=1 if current else 0, horizontal=True,
                key=f"status_{staff_cafe}_{chosen_table}",
            )
            if st.button("이용 상태 저장", key="save_status"):
                cafe["tables"][chosen_table]["occupied"] = new_status == "이용 중"
                persist()
                st.success(f"{chosen_table} 상태를 저장했습니다.")
                st.rerun()

            with st.expander("테이블 삭제"):
                delete_table = st.selectbox("삭제할 테이블", table_ids, key="delete_table_select")
                if st.button("선택한 테이블 삭제", type="secondary"):
                    del cafe["tables"][delete_table]
                    persist()
                    st.success("테이블을 삭제했습니다.")
                    st.rerun()
        else:
            st.info("등록된 테이블이 없습니다.")

        st.markdown("#### 4. 콘센트 위치 등록")
        with st.form("add_outlet_form"):
            x, y = st.columns(2)
            outlet_row = x.number_input("콘센트 세로 위치 (1~6)", min_value=1, max_value=ROWS, value=1)
            outlet_col = y.number_input("콘센트 가로 위치 (1~6)", min_value=1, max_value=COLS, value=1)
            add_outlet = st.form_submit_button("콘센트 위치 추가")
            if add_outlet:
                pos = {"row": int(outlet_row), "col": int(outlet_col)}
                if pos in cafe["outlets"]:
                    st.error("이미 등록된 콘센트 위치입니다.")
                else:
                    cafe["outlets"].append(pos)
                    persist()
                    st.success("콘센트 위치를 추가했습니다.")
                    st.rerun()

        if cafe["outlets"]:
            outlet_labels = [f"{i + 1}. {o['row']}행 {o['col']}열" for i, o in enumerate(cafe["outlets"])]
            outlet_to_remove = st.selectbox(
                "삭제할 콘센트 위치", range(len(outlet_labels)),
                format_func=lambda i: outlet_labels[i], key="remove_outlet_select",
            )
            if st.button("선택한 콘센트 삭제"):
                cafe["outlets"].pop(outlet_to_remove)
                persist()
                st.success("콘센트 위치를 삭제했습니다.")
                st.rerun()

        st.markdown("#### 5. 현재 배치도 미리보기")
        render_floor_plan(staff_cafe, cafe, admin=True)

        st.markdown("#### 6. 카페 삭제")
        with st.expander("카페 삭제"):
            st.warning("카페를 삭제하면 해당 카페의 테이블, 콘센트, 메뉴 정보도 함께 삭제됩니다.")
            confirm_delete = st.checkbox(f"'{staff_cafe}' 카페를 삭제하는 데 동의합니다.")
            if st.button("이 카페 삭제", disabled=not confirm_delete):
                del st.session_state.cafes[staff_cafe]
                persist()
                st.success("카페를 삭제했습니다.")
                st.rerun()

st.divider()
st.caption(
    "메뉴는 모든 카페에 기본 제공되며, 직원이 매장별 추가 메뉴를 등록할 수 있습니다. "
    "좌석 배치도는 6×6 격자 기준입니다."
)
