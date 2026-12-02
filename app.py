from datetime import date
import pandas as pd
import psycopg2
import streamlit as st

st.set_page_config(
    page_title="Інтерфейс БД «Скиньте на банку»",
    layout="wide",
    initial_sidebar_state="expanded",
)


def fmt_uah(val: float) -> str:
    return f"{float(val):,.0f}".replace(",", " ") + " грн"


st.markdown(
    """
    <style>
        /* Прибираємо стандартну верхню панель Streamlit ("Deploy" і меню) */
        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        header[data-testid="stHeader"] {
            display: none !important;
            visibility: hidden !important;
            height: 0 !important;
        }
        .stMainBlockContainer, .block-container {
            padding-top: 1.5rem !important;
            padding-bottom: 2.5rem !important;
        }

        .stApp {
            background-color: #f4f7f5;
            color: #15221a;
        }

        /* Бічне меню — жорстко зафіксоване у відкритому стані */
        section[data-testid="stSidebar"],
        [data-testid="stSidebar"] {
            background-color: #092117 !important;
            border-right: 1px solid #133526 !important;
            transform: none !important;
            margin-left: 0 !important;
            width: 280px !important;
            min-width: 280px !important;
            max-width: 280px !important;
            display: flex !important;
            visibility: visible !important;
            opacity: 1 !important;
            position: relative !important;
        }
        [data-testid="stSidebar"] * {
            color: #e4efe9;
        }

        /* Ховаємо всі варіанти кнопок згортання/розгортання бічної панелі */
        [data-testid="stSidebarCollapseButton"],
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="collapsedControl"],
        button[kind="header"] {
            display: none !important;
            visibility: hidden !important;
            pointer-events: none !important;
        }

        /* Кнопки навігації в бічному меню */
        [data-testid="stSidebar"] .stButton > button {
            width: 100% !important;
            justify-content: flex-start !important;
            text-align: left !important;
            background-color: transparent !important;
            border: 1px solid transparent !important;
            border-radius: 10px !important;
            padding: 10px 14px !important;
            margin-bottom: 4px !important;
            box-shadow: none !important;
        }
        [data-testid="stSidebar"] .stButton > button *,
        [data-testid="stSidebar"] .stButton > button p,
        [data-testid="stSidebar"] .stButton > button span {
            color: #d6e6de !important;
            font-size: 14px !important;
            font-weight: 600 !important;
        }
        [data-testid="stSidebar"] .stButton > button:hover {
            background-color: #123324 !important;
            border-color: #1b4633 !important;
        }

        /* Активна кнопка навігації в бічному меню */
        .sb-active-btn .stButton > button,
        .sb-active-btn .stButton > button:hover {
            background-color: #146c3e !important;
            border-color: #1d8a51 !important;
        }
        .sb-active-btn .stButton > button *,
        .sb-active-btn .stButton > button p,
        .sb-active-btn .stButton > button span {
            color: #ffffff !important;
        }

        .sb-top-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background-color: #133626;
            color: #5ee29c !important;
            border: 1px solid #225940;
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
            margin-bottom: 14px;
        }
        .sb-brand-row {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 20px;
        }
        .sb-logo {
            width: 40px;
            height: 40px;
            border-radius: 10px;
            background-color: #146c3e;
            color: #ffffff !important;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
            font-weight: 800;
            flex-shrink: 0;
        }
        .sb-title {
            font-size: 17px;
            font-weight: 700;
            line-height: 1.2;
            color: #ffffff !important;
        }
        .sb-sub {
            font-size: 12px;
            color: #9ab5a7 !important;
            line-height: 1.25;
            margin-top: 2px;
        }
        .sb-section-lbl {
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.06em;
            color: #7c9a8b !important;
            margin: 6px 0 10px 2px;
        }
        .sb-about-box {
            background-color: #102b1f;
            border: 1px solid #1d4734;
            border-radius: 12px;
            padding: 14px;
            font-size: 12px;
            line-height: 1.48;
            color: #c5d8ce !important;
            margin-top: 20px;
        }
        .sb-about-title {
            color: #f08a24 !important;
            font-weight: 700;
            margin-bottom: 6px;
            font-size: 13px;
        }
        .sb-about-foot {
            margin-top: 10px;
            padding-top: 8px;
            border-top: 1px solid #1d4734;
            font-size: 11px;
            color: #9ab5a7 !important;
        }
        .sb-about-foot span {
            color: #4ade80 !important;
            font-weight: 600;
        }

        /* Заголовок сторінки */
        .page-header-row {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 18px;
        }
        .page-title {
            font-size: 30px;
            font-weight: 800;
            color: #111d16;
            margin: 0;
            line-height: 1.2;
        }
        .page-sub {
            font-size: 14px;
            color: #65786e;
            margin-top: 4px;
        }
        .date-pill {
            background-color: #e7f6ed;
            color: #136b3d;
            border: 1px solid #bde5cd;
            padding: 6px 12px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
            white-space: nowrap;
        }

        /* KPI картки */
        .kpi-box {
            background-color: #ffffff;
            border: 1px solid #e1e9e4;
            border-radius: 14px;
            padding: 18px 20px;
            box-shadow: 0 1px 2px rgba(16, 24, 40, 0.03);
            margin-bottom: 14px;
        }
        .kpi-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 13px;
            font-weight: 600;
            color: #3d4f45;
            margin-bottom: 8px;
        }
        .ring-green { width: 10px; height: 10px; border-radius: 50%; border: 2px solid #16a34a; display: inline-block; }
        .ring-amber { width: 10px; height: 10px; border-radius: 50%; border: 2px solid #d97706; display: inline-block; }
        .ring-gray  { width: 10px; height: 10px; border-radius: 50%; border: 2px solid #9ca3af; display: inline-block; }
        .kpi-num { font-size: 28px; font-weight: 800; color: #146c3e; margin-bottom: 4px; line-height: 1.15; }
        .kpi-num-amber { font-size: 28px; font-weight: 800; color: #c26a0a; margin-bottom: 4px; line-height: 1.15; }
        .kpi-num-dark { font-size: 28px; font-weight: 800; color: #111d16; margin-bottom: 4px; line-height: 1.15; }
        .kpi-desc { font-size: 12px; color: #7c8e84; }

        /* Заголовки секцій */
        .sec-head {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-top: 8px;
            margin-bottom: 10px;
        }
        .sec-h { font-size: 18px; font-weight: 700; color: #111d16; margin: 0; }
        .sec-sub { font-size: 13px; color: #6e8076; margin-top: 2px; }
        .cnt-pill {
            background-color: #e7f6ed;
            color: #136b3d;
            font-size: 12px;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 999px;
            white-space: nowrap;
        }

        /* Кнопки в основній частині */
        .stMain button {
            background-color: #ffffff !important;
            color: #15221a !important;
            border: 1px solid #d5e0da !important;
            border-radius: 9px !important;
            font-weight: 600 !important;
        }
        .stMain button *, .stMain button p, .stMain button span {
            color: #15221a !important;
        }
        .stMain button:hover {
            border-color: #146c3e !important;
            background-color: #f4faf6 !important;
        }
        .st-key-btn_run_q button,
        div[data-testid="stFormSubmitButton"] button {
            background-color: #146c3e !important;
            border-color: #146c3e !important;
        }
        .st-key-btn_run_q button *,
        div[data-testid="stFormSubmitButton"] button * {
            color: #ffffff !important;
        }
        .st-key-btn_run_q button:hover,
        div[data-testid="stFormSubmitButton"] button:hover {
            background-color: #0e522e !important;
        }

        .journal-box {
            background-color: #ffffff;
            border: 1px solid #e1e9e4;
            border-radius: 14px;
            padding: 18px;
        }
        .journal-empty {
            background-color: #f7faf8;
            border: 1px solid #e6eee9;
            border-radius: 10px;
            padding: 14px;
            text-align: center;
            font-size: 12px;
            color: #7c8e84;
            margin-top: 10px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def _create_connection():
    cfg = st.secrets["postgres"]
    return psycopg2.connect(
        host=cfg["host"],
        port=cfg["port"],
        dbname=cfg["dbname"],
        user=cfg["user"],
        password=cfg["password"],
        sslmode=cfg.get("sslmode", "require"),
        connect_timeout=10,
    )


@st.cache_resource
def get_connection():
    return _create_connection()


def get_active_connection():
    conn = get_connection()
    if conn.closed != 0:
        st.cache_resource.clear()
        conn = get_connection()
    return conn


def run_df(sql: str, params=None) -> pd.DataFrame:
    try:
        conn = get_active_connection()
        return pd.read_sql_query(sql, conn, params=params)
    except (psycopg2.InterfaceError, psycopg2.OperationalError):
        st.cache_resource.clear()
        conn = get_connection()
        return pd.read_sql_query(sql, conn, params=params)


def exec_sql(sql: str, params=None):
    try:
        conn = get_active_connection()
        with conn.cursor() as cur:
            cur.execute(sql, params)
        conn.commit()
    except (psycopg2.InterfaceError, psycopg2.OperationalError):
        st.cache_resource.clear()
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql, params)
        conn.commit()


for k, v in {
    "page_section": "Аналітика та звіти",
    "input_tab": "+ Новий благодійник",
    "selected_table": "fundraising_campaigns",
    "change_log": [],
}.items():
    if k not in st.session_state:
        st.session_state[k] = v


def log_change(msg: str):
    st.session_state["change_log"].insert(0, f"{date.today()} — {msg}")


table_col_renames = {
    "id": "КОД",
    "full_name": "ПІБ / НАЗВА",
    "role": "ПОСАДА",
    "email": "ЕЛЕКТРОННА ПОШТА",
    "phone": "ТЕЛЕФОН",
    "donor_type": "КАТЕГОРІЯ",
    "title": "НАЗВА ЗБОРУ",
    "target_amount": "ЦІЛЬОВА СУМА (ГРН)",
    "goal": "ЦІЛЬОВА СУМА (ГРН)",
    "start_date": "ДАТА СТАРТУ",
    "end_date": "ДАТА ЗАВЕРШЕННЯ",
    "status": "СТАТУС",
    "donor_id": "КОД БЛАГОДІЙНИКА",
    "campaign_id": "КОД ЗБОРУ",
    "amount": "СУМА (ГРН)",
    "donation_date": "ДАТА ПОЖЕРТВИ",
    "is_regular": "РЕГУЛЯРНА",
    "payment_method": "СПОСІБ ОПЛАТИ",
    "company_name": "НАЗВА ПОСТАЧАЛЬНИКА",
    "edrpou": "ЄДРПОУ",
    "contact_person": "КОНТАКТНА ОСОБА",
    "supplier_id": "КОД ПОСТАЧАЛЬНИКА",
    "created_by": "ВІДПОВІДАЛЬНИЙ",
    "purchase_date": "ДАТА ЗАКУПІВЛІ",
    "contract_number": "НОМЕР ДОГОВОРУ",
    "donation_id": "КОД ПОЖЕРТВИ",
    "purchase_id": "КОД ЗАКУПІВЛІ",
    "allocated_amount": "СПРЯМОВАНА СУМА (ГРН)",
    "name": "НАЙМЕНУВАННЯ",
    "category": "КАТЕГОРІЯ",
    "unit_price": "ЦІНА ЗА ОДИНИЦЮ (ГРН)",
    "description": "ОПИС",
    "model_name": "МОДЕЛЬ ДРОНА",
    "drone_type": "ТИП БПЛА",
    "specs": "ХАРАКТЕРИСТИКИ",
    "machinery_type": "ТИП ТЕХНІКИ",
    "vin_or_serial": "СЕРІЙНИЙ / VIN НОМЕР",
    "equipment_id": "КОД СПОРЯДЖЕННЯ",
    "drone_id": "КОД ДРОНА",
    "machinery_id": "КОД ТЕХНІКИ",
    "quantity": "КІЛЬКІСТЬ",
    "line_total": "СУМА ПОЗИЦІЇ (ГРН)",
    "unit_code": "ШИФР ПІДРОЗДІЛУ",
    "unit_name": "НАЗВА ПІДРОЗДІЛУ",
    "direction": "НАПРЯМОК",
    "commander_contact": "КОНТАКТ КОМАНДУВАННЯ",
    "shipment_date": "ДАТА ВІДПРАВЛЕННЯ",
    "waybill_number": "НОМЕР НАКЛАДНОЇ",
    "shipment_id": "КОД ВІДПРАВЛЕННЯ",
    "unit_id": "КОД ПІДРОЗДІЛУ",
    "report_date": "ДАТА ЗВІТУ",
    "usage_status": "СТАН ВИКОРИСТАННЯ",
    "usage_details": "ДЕТАЛІ",
}


def rename_table_cols(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    out = df.copy()
    out.columns = [table_col_renames.get(str(c).lower(), str(c).upper()) for c in out.columns]
    return out


def format_query_result(q_code: str, df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    out = df.copy()
    cols_map = {
        "q1": ["ПІБ / НАЗВА БЛАГОДІЙНИКА", "ТИП БЛАГОДІЙНИКА", "СУМА ПОЖЕРТВ (ГРН)", "КІЛЬКІСТЬ ПОЖЕРТВ"],
        "q2": ["ПОСТАЧАЛЬНИК", "КІЛЬКІСТЬ ЗАКУПІВЕЛЬ"],
        "q3": ["ПОСТАЧАЛЬНИК", "ДАТА ЗАКУПІВЛІ", "СТАТУС", "КІЛЬКІСТЬ", "НАЙМЕНУВАННЯ"],
        "q4": ["ПІДРОЗДІЛ", "ЗАГАЛЬНА КІЛЬКІСТЬ СПОРЯДЖЕННЯ"],
        "q5": ["МОДЕЛЬ ДРОНА"],
        "q8": ["СЕРЕДНЯ СУМА ПОЖЕРТВ (ГРН)"],
        "q10": ["КОД ВІДПРАВЛЕННЯ", "КІЛЬКІСТЬ СПОРЯДЖЕННЯ", "КІЛЬКІСТЬ ТЕХНІКИ"],
        "q12": ["ПІДРОЗДІЛ", "ЗАГАЛЬНА КІЛЬКІСТЬ ДРОНІВ"],
        "q14": ["ПІДРОЗДІЛ / БЛАГОДІЙНИК", "ЗАГАЛЬНА СУМА (ГРН)"],
        "q15": ["ТИП ТЕХНІКИ", "КІЛЬКІСТЬ ЗАКУПІВЕЛЬ"],
    }
    if q_code in cols_map and len(cols_map[q_code]) == len(out.columns):
        out.columns = cols_map[q_code]
    elif q_code == "q7" and len(out.columns) == 2:
        out.columns = ["ПІДРОЗДІЛ", "КІЛЬКІСТЬ ПОСТАЧАЛЬНИКІВ"]
    elif q_code == "q9":
        out = out.rename(columns={
            "id": "КОД",
            "donor_id": "КОД БЛАГОДІЙНИКА",
            "campaign_id": "КОД ЗБОРУ",
            "amount": "СУМА (ГРН)",
            "donation_date": "ДАТА ПОЖЕРТВИ",
            "is_regular": "РЕГУЛЯРНА",
            "payment_method": "СПОСІБ ОПЛАТИ",
            "total_sum": "ЗАГАЛЬНИЙ ОБСЯГ (ГРН)",
        })
    else:
        out = rename_table_cols(out)
    return out


def build_dynamic_chart(df: pd.DataFrame, q_title: str):
    if df.empty or len(df) < 2:
        return None
    skip_tokens = ("КОД", "ID", "РІК", "YEAR", "ДАТА", "DATE", "ТЕЛЕФОН", "ЄДРПОУ")
    num_cols = [
        c for c in df.select_dtypes(include=["number"]).columns
        if not any(tok in str(c).upper() for tok in skip_tokens)
    ]
    if not num_cols:
        return None
    label_cols = [c for c in df.columns if c not in num_cols]
    lbl_col = label_cols[0] if label_cols else None
    val_col = num_cols[0]
    plot_df = df[[lbl_col, val_col]].copy() if lbl_col else df[[val_col]].copy()
    plot_df[val_col] = pd.to_numeric(plot_df[val_col], errors="coerce")
    plot_df = plot_df.dropna(subset=[val_col])
    if plot_df.empty or len(plot_df) < 2:
        return None
    if lbl_col:
        plot_df[lbl_col] = plot_df[lbl_col].astype(str)
        plot_df = plot_df.set_index(lbl_col)
    return (
        f"Візуалізація: {q_title}",
        f"Показник «{val_col}» за поточним запитом",
        plot_df,
    )


# --- БІЧНЕ МЕНЮ ---
with st.sidebar:
    st.markdown('<div class="sb-top-badge">● Система обліку фонду</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="sb-brand-row">
            <div class="sb-logo">e</div>
            <div>
                <div class="sb-title">Скиньте на банку</div>
                <div class="sb-sub">Благодійний фонд підтримки армії</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="sb-section-lbl">РОЗДІЛИ СИСТЕМИ</div>', unsafe_allow_html=True)

    menu_options = [
        ("Аналітика та звіти", "📈  Аналітика та звіти"),
        ("Введення даних", "⊕  Введення даних"),
        ("Дані фонду (таблиці)", "🗄️  Дані фонду (таблиці)"),
    ]
    for sec_name, sec_btn_label in menu_options:
        is_current = st.session_state["page_section"] == sec_name
        wrapper_cls = "sb-active-btn" if is_current else ""
        st.markdown(f'<div class="{wrapper_cls}">', unsafe_allow_html=True)
        if st.button(sec_btn_label, key=f"sb_nav_{sec_name}", use_container_width=True):
            st.session_state["page_section"] = sec_name
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class="sb-about-box">
            <div class="sb-about-title">ⓘ Про систему</div>
            Інтерфейс забезпечує швидке введення інформації про пожертви,
            закупівлі й відправлення, а також формування аналітичних звітів
            за базою даних фонду.
            <div class="sb-about-foot">
                Команда «Скиньте на банку» · <span>15 реєстрів</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

section = st.session_state["page_section"]


def execute_analytics_query(q_code: str, param_val) -> pd.DataFrame:
    if q_code == "q1":
        if param_val == "Усі категорії":
            return run_df(
                """
                select d.full_name, d.donor_type, sum(m.amount), count(m.amount)
                from donations as m
                join donors as d
                on m.donor_id = d.id
                group by d.id, d.full_name, d.donor_type;
                """
            )
        return run_df(
            """
            select d.full_name, d.donor_type, sum(m.amount), count(m.amount)
            from donations as m
            join donors as d
            on m.donor_id = d.id
            where d.donor_type = %s
            group by d.id, d.full_name, d.donor_type;
            """,
            (param_val,),
        )
    if q_code == "q2":
        return run_df(
            """
            select s.company_name, count(*)
            from purchases as p
            join suppliers as s
            on p.supplier_id = s.id
            group by s.id
            having count(*) = (
                select count(*) as a
                from purchases
                group by supplier_id
                order by a desc
                limit 1
            );
            """
        )
    if q_code == "q3":
        return run_df(
            """
            with i as (
                select i.id, i.purchase_id, i.quantity, i.unit_price,
                       case
                           when i.drone_id is not null then d.model_name
                           when i.machinery_id is not null then m.name
                           when i.equipment_id is not null then e.name
                           else '1'
                       end as item_name
                from purchase_items as i
                left join drones as d on d.id = i.drone_id
                left join equipment as e on e.id = i.equipment_id
                left join machinery as m on m.id = i.machinery_id
            )
            select s.company_name, p.purchase_date, p.status, i.quantity, i.item_name
            from purchases as p
            join i on i.purchase_id = p.id
            join suppliers as s on p.supplier_id = s.id
            where now() - purchase_date <= (%s * interval '1 day');
            """,
            (int(param_val),),
        )
    if q_code == "q4":
        return run_df(
            """
            select unit_name, sum(quantity) as s
            from shipment_items
            join army_units on army_units.id = shipment_items.unit_id
            where equipment_id is not null
            group by army_units.id
            having sum(quantity) = (
                select sum(quantity) as sq
                from shipment_items
                where equipment_id is not null
                group by unit_id
                order by sq desc
                limit 1
            );
            """
        )
    if q_code == "q5":
        return run_df(
            """
            select distinct (d.model_name)
            from shipments as s
            join shipment_items as si on s.id = si.shipment_id
            join drones as d on d.id = si.drone_id
            where now() - shipment_date <= (%s * interval '1 day');
            """,
            (int(param_val),),
        )
    if q_code == "q6":
        return run_df(
            """
            select *
            from donations
            where id in (select donation_id from donation_purchases);
            """
        )
    if q_code == "q7":
        return run_df(
            """
            with si as (
                select case
                           when i.drone_id is not null then i.drone_id * 10 + 1
                           when i.machinery_id is not null then i.machinery_id * 10 + 2
                           when i.equipment_id is not null then i.equipment_id * 10 + 3
                           else 1
                       end as item_name,
                       unit_id
                from shipment_items as i
            ),
            pi as (
                select case
                           when i.drone_id is not null then i.drone_id * 10 + 1
                           when i.machinery_id is not null then i.machinery_id * 10 + 2
                           when i.equipment_id is not null then i.equipment_id * 10 + 3
                           else 1
                       end as item_name,
                       purchase_id
                from purchase_items as i
            )
            select au.unit_name, count(distinct(s.company_name))
            from army_units au
            join si on si.unit_id = au.id
            join pi on pi.item_name = si.item_name
            join purchases p on pi.purchase_id = p.id
            join suppliers s on p.supplier_id = s.id
            group by au.unit_name
            having count(distinct(s.company_name)) > 1;
            """
        )
    if q_code == "q8":
        return run_df(
            """
            select avg(amount)
            from donations;
            """
        )
    if q_code == "q9":
        return run_df(
            """
            select *, (
                select sum(amount)
                from donations
                where is_regular is true
            ) as total_sum
            from donations
            where is_regular is true;
            """
        )
    if q_code == "q10":
        return run_df(
            """
            select shipment_id, count(equipment_id) as count_eq, count(machinery_id) as count_ma
            from shipment_items
            group by shipment_id
            having count(equipment_id) > 1 and count(machinery_id) > 1;
            """
        )
    if q_code == "q11":
        return run_df(
            """
            select *
            from reports
            where now() - report_date <= (%s * interval '1 day');
            """,
            (int(param_val),),
        )
    if q_code == "q12":
        return run_df(
            """
            select unit_name, sum(quantity) as s
            from shipment_items
            join army_units on army_units.id = shipment_items.unit_id
            where drone_id is not null
            group by army_units.id
            having sum(quantity) = (
                select sum(quantity) as sq
                from shipment_items
                where drone_id is not null
                group by unit_id
                order by sq desc
                limit 1
            );
            """
        )
    if q_code == "q13":
        return run_df(
            """
            select *
            from suppliers
            where id in (
                select supplier_id
                from purchases
                group by supplier_id
                having count(*) > 1
            );
            """
        )
    if q_code == "q14":
        return run_df(
            """
            select full_name, sum(amount) as sq
            from donations
            join donors on donors.id = donations.donor_id
            group by donors.id
            having sum(amount) = (
                select sum(amount) as sq
                from donations
                group by donor_id
                order by sq desc
                limit 1
            );
            """
        )
    if q_code == "q15":
        return run_df(
            """
            select m.machinery_type, count(*)
            from purchase_items as pi
            join machinery as m on pi.machinery_id = m.id
            group by m.machinery_type;
            """
        )
    return pd.DataFrame()


# ==============================================================================
# 1. АНАЛІТИКА ТА ЗВІТИ
# ==============================================================================
if section == "Аналітика та звіти":
    st.markdown(
        f"""
        <div class="page-header-row">
            <div>
                <div class="page-title">Аналітика та звіти</div>
                <div class="page-sub">Формування вибірок за параметрами та візуалізація показників діяльності фонду</div>
            </div>
            <div class="date-pill">● Станом на: {date.today().strftime("%d.%m.%Y")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        total_donated = float(run_df("SELECT COALESCE(SUM(amount), 0) AS s FROM donations;")["s"].iloc[0])
        donations_cnt = int(run_df("SELECT COUNT(*) AS c FROM donations;")["c"].iloc[0])
        donors_cnt = int(run_df("SELECT COUNT(*) AS c FROM donors;")["c"].iloc[0])

        active_camps = int(run_df("SELECT COUNT(*) AS c FROM fundraising_campaigns WHERE status = 'active';")["c"].iloc[0])
        total_camps = int(run_df("SELECT COUNT(*) AS c FROM fundraising_campaigns;")["c"].iloc[0])

        purchases_cnt = int(run_df("SELECT COUNT(*) AS c FROM purchases;")["c"].iloc[0])
        suppliers_cnt = int(run_df("SELECT COUNT(*) AS c FROM suppliers;")["c"].iloc[0])

        delivered_ships = int(run_df("SELECT COUNT(*) AS c FROM shipments WHERE status = 'delivered';")["c"].iloc[0])
        total_ships = int(run_df("SELECT COUNT(*) AS c FROM shipments;")["c"].iloc[0])
        units_cnt = int(run_df("SELECT COUNT(*) AS c FROM army_units;")["c"].iloc[0])

        k1, k2 = st.columns(2)
        with k1:
            st.markdown(
                f"""
                <div class="kpi-box">
                    <div class="kpi-top"><span>Зібрано пожертв</span><span class="ring-green"></span></div>
                    <div class="kpi-num">{fmt_uah(total_donated)}</div>
                    <div class="kpi-desc">{donations_cnt} надходжень від {donors_cnt} благодійників</div>
                </div>
                <div class="kpi-box">
                    <div class="kpi-top"><span>Оформлено закупівель</span><span class="ring-gray"></span></div>
                    <div class="kpi-num-dark">{purchases_cnt} договорів</div>
                    <div class="kpi-desc">У {suppliers_cnt} перевірених постачальників</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with k2:
            st.markdown(
                f"""
                <div class="kpi-box">
                    <div class="kpi-top"><span>Активні цільові збори</span><span class="ring-amber"></span></div>
                    <div class="kpi-num-amber">{active_camps} з {total_camps}</div>
                    <div class="kpi-desc">Відкриті збори фонду</div>
                </div>
                <div class="kpi-box">
                    <div class="kpi-top"><span>Доставлено відправлень</span><span class="ring-green"></span></div>
                    <div class="kpi-num">{delivered_ships} з {total_ships}</div>
                    <div class="kpi-desc">Для {units_cnt} військових підрозділів</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    except Exception as e:
        st.error(f"Помилка завантаження метрик: {e}")

    queries_meta = {
        "1. Сума та кількість пожертв по благодійниках": "q1",
        "2. Постачальники з найбільшою кількістю закупівель": "q2",
        "3. Закупівлі за останні N днів": "q3",
        "4. Підрозділи, які отримали найбільше спорядження": "q4",
        "5. Дрони, передані підрозділам за останні N днів": "q5",
        "6. Пожертви, які використовувалися для закупівель": "q6",
        "7. Підрозділи з постачанням від кількох постачальників": "q7",
        "8. Середня сума пожертв": "q8",
        "9. Регулярні пожертви та їхній загальний обсяг": "q9",
        "10. Відправлення з кількома видами майна": "q10",
        "11. Звіти про використання за останні N днів": "q11",
        "12. Підрозділи, які отримали найбільше дронів": "q12",
        "13. Постачальники з більш ніж однією закупівлею": "q13",
        "14. Благодійники з найбільшими сумами пожертв": "q14",
        "15. Кількість закупівель для кожного типу техніки": "q15",
    }

    c_q, c_p, c_b = st.columns([3.2, 2, 1.1])
    with c_q:
        q_title = st.selectbox("ОБЕРІТЬ АНАЛІТИЧНИЙ ЗАПИТ", list(queries_meta.keys()), key="q_select")

    q_code = queries_meta[q_title]
    param_val = None

    with c_p:
        if q_code == "q1":
            param_val = st.selectbox("ТИП БЛАГОДІЙНИКА", ["Усі категорії", "individual", "company"], key="p_q1")
        elif q_code == "q3":
            param_val = st.number_input("ПЕРІОД (ДНІВ)", min_value=1, max_value=3650, value=91, key="p_q3")
        elif q_code in ("q5", "q11"):
            param_val = st.number_input("ПЕРІОД (ДНІВ)", min_value=1, max_value=3650, value=366, key=f"p_{q_code}")
        else:
            st.text_input("ПАРАМЕТР ЗАПИТУ", value="Не потрібен", disabled=True, key="p_none")

    with c_b:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        run_btn = st.button("Сформувати", key="btn_run_q", use_container_width=True)

    state_sig = f"{q_code}|{param_val}"
    if run_btn or st.session_state.get("last_q_sig") != state_sig:
        try:
            df_raw = execute_analytics_query(q_code, param_val)
            st.session_state["analytics_df"] = format_query_result(q_code, df_raw)
            st.session_state["analytics_title"] = q_title
            st.session_state["analytics_err"] = None
            st.session_state["last_q_sig"] = state_sig
        except Exception as e:
            st.session_state["analytics_err"] = f"Помилка виконання запиту: {e}"

    if st.session_state.get("analytics_err"):
        st.error(st.session_state["analytics_err"])
    else:
        df = st.session_state.get("analytics_df", pd.DataFrame())
        shown_title = st.session_state.get("analytics_title", q_title)

        st.markdown(
            f"""
            <div class="sec-head">
                <div>
                    <div class="sec-h">{shown_title}</div>
                    <div class="sec-sub">Табличне представлення даних</div>
                </div>
                <div class="cnt-pill">{len(df)} записів</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.dataframe(df, use_container_width=True, hide_index=True)

        try:
            dyn_chart = build_dynamic_chart(df, shown_title)
            if dyn_chart is not None:
                ch_h, ch_sub, plot_df = dyn_chart
                st.markdown(
                    f"""
                    <div class="sec-head" style="margin-top:24px;">
                        <div>
                            <div class="sec-h">{ch_h}</div>
                            <div class="sec-sub">{ch_sub}</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.bar_chart(plot_df, color="#146c3e")
            else:
                chart_df = run_df(
                    """
                    select d.full_name as "Благодійник", sum(m.amount) as "Загальний внесок (грн)"
                    from donations as m
                    join donors as d on m.donor_id = d.id
                    group by d.id, d.full_name
                    order by d.id;
                    """
                )
                if not chart_df.empty:
                    st.markdown(
                        """
                        <div class="sec-head" style="margin-top:24px;">
                            <div>
                                <div class="sec-h">Загальний внесок по благодійниках (грн)</div>
                                <div class="sec-sub">Загальний показник по фонду (для вибраного запиту недостатньо числових значень для графіка)</div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    st.bar_chart(chart_df.set_index("Благодійник"), color="#146c3e")
        except Exception as e:
            st.error(f"Помилка завантаження графіка: {e}")


# ==============================================================================
# 2. ВНЕСЕННЯ ДАНИХ
# ==============================================================================
elif section == "Введення даних":
    st.markdown(
        """
        <div class="page-header-row">
            <div>
                <div class="page-title">Введення даних</div>
                <div class="page-sub">Додавання нових записів до бази даних фонду з миттєвим оновленням аналітики та реєстрів</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_labels = [
        "+ Новий благодійник",
        "+ Нова пожертва",
        "+ Нова закупівля",
        "+ Нове відправлення",
        "+ Звіт підрозділу",
    ]
    t_cols = st.columns(5)
    for i, lbl in enumerate(tab_labels):
        with t_cols[i]:
            if st.button(lbl, key=f"itab_{i}", use_container_width=True):
                st.session_state["input_tab"] = lbl
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    active_tab = st.session_state["input_tab"]
    left_f, right_j = st.columns([2.3, 1])

    with left_f:
        if active_tab == "+ Новий благодійник":
            st.markdown('<div class="sec-h">Реєстрація нового благодійника</div><div class="sec-sub">Додавання фізичної особи або організації-благодійника до реєстру фонду</div><br>', unsafe_allow_html=True)
            with st.form("form_donor"):
                full_name = st.text_input("ПІБ або назва організації *", placeholder="Наприклад: Бойко Олександр Миколайович або ТОВ 'Світанок'")
                c1, c2 = st.columns(2)
                with c1:
                    donor_type = st.selectbox("Категорія благодійника *", ["individual", "company"])
                with c2:
                    phone = st.text_input("Контактний телефон", placeholder="+380671234567")
                email = st.text_input("Електронна пошта", placeholder="donor@example.ua")
                if st.form_submit_button("Зберегти благодійника"):
                    if not full_name.strip():
                        st.error("Вкажіть ПІБ або назву організації.")
                    else:
                        try:
                            exec_sql(
                                "INSERT INTO donors (full_name, donor_type, email, phone) VALUES (%s, %s, %s, %s);",
                                (full_name.strip(), donor_type, email.strip() or None, phone.strip() or None),
                            )
                            log_change(f"Додано благодійника: {full_name.strip()}")
                            st.success("Благодійника успішно додано в БД!")
                        except Exception as e:
                            st.error(f"Помилка БД: {e}")

        elif active_tab == "+ Нова пожертва":
            st.markdown('<div class="sec-h">Реєстрація нової пожертви</div><div class="sec-sub">Внесення надходження на цільовий збір або загальний рахунок фонду</div><br>', unsafe_allow_html=True)
            try:
                d_df = run_df("SELECT id, full_name FROM donors ORDER BY full_name;")
                c_df = run_df("SELECT id, title FROM fundraising_campaigns ORDER BY id;")
                d_map = {r["full_name"]: int(r["id"]) for _, r in d_df.iterrows()}
                c_map = {"Загальний рахунок фонду": None}
                c_map.update({r["title"]: int(r["id"]) for _, r in c_df.iterrows()})

                with st.form("form_donation"):
                    col1, col2 = st.columns(2)
                    with col1:
                        d_sel = st.selectbox("Благодійник *", list(d_map.keys()))
                    with col2:
                        c_sel = st.selectbox("Цільовий збір (банка)", list(c_map.keys()))
                    a1, a2, a3 = st.columns(3)
                    with a1:
                        amt = st.number_input("Сума, грн *", min_value=1.0, step=100.0, value=5000.0)
                    with a2:
                        dt = st.date_input("Дата пожертви *", value=date.today())
                    with a3:
                        pm = st.selectbox("Спосіб оплати *", ["card", "bank_transfer", "apple_pay", "google_pay"])
                    reg = st.checkbox("Регулярна щомісячна пожертва")
                    if st.form_submit_button("Зареєструвати пожертву"):
                        exec_sql(
                            "INSERT INTO donations (donor_id, campaign_id, amount, donation_date, is_regular, payment_method) VALUES (%s, %s, %s, %s, %s, %s);",
                            (d_map[d_sel], c_map[c_sel], float(amt), dt, bool(reg), pm),
                        )
                        log_change(f"Пожертва {fmt_uah(amt)} від {d_sel}")
                        st.success("Пожертву додано!")
            except Exception as e:
                st.error(f"Помилка: {e}")

        elif active_tab == "+ Нова закупівля":
            st.markdown('<div class="sec-h">Оформлення нової закупівлі</div><div class="sec-sub">Реєстрація договору постачання у постачальника фонду</div><br>', unsafe_allow_html=True)
            try:
                s_df = run_df("SELECT id, company_name FROM suppliers ORDER BY company_name;")
                u_df = run_df("SELECT id, full_name FROM users ORDER BY full_name;")
                s_map = {r["company_name"]: int(r["id"]) for _, r in s_df.iterrows()}
                u_map = {r["full_name"]: int(r["id"]) for _, r in u_df.iterrows()}

                with st.form("form_purchase"):
                    c1, c2 = st.columns(2)
                    with c1:
                        s_sel = st.selectbox("Постачальник *", list(s_map.keys()))
                    with c2:
                        u_sel = st.selectbox("Відповідальний працівник *", list(u_map.keys()))
                    p1, p2, p3 = st.columns(3)
                    with p1:
                        cnt_num = st.text_input("Номер договору *", value="ДГ-2026/087")
                    with p2:
                        p_dt = st.date_input("Дата закупівлі *", value=date.today())
                    with p3:
                        st_p = st.selectbox("Статус *", ["paid", "delivered", "pending"])
                    if st.form_submit_button("Зберегти закупівлю"):
                        exec_sql(
                            "INSERT INTO purchases (supplier_id, created_by, purchase_date, contract_number, status) VALUES (%s, %s, %s, %s, %s);",
                            (s_map[s_sel], u_map[u_sel], p_dt, cnt_num.strip(), st_p),
                        )
                        log_change(f"Закупівля {cnt_num.strip()} ({s_sel})")
                        st.success("Закупівлю збережено!")
            except Exception as e:
                st.error(f"Помилка: {e}")

        elif active_tab == "+ Нове відправлення":
            st.markdown('<div class="sec-h">Формування відправлення на фронт</div><div class="sec-sub">Створення накладної та закріплення майна за військовим підрозділом</div><br>', unsafe_allow_html=True)
            try:
                u_df = run_df("SELECT id, full_name FROM users ORDER BY id;")
                un_df = run_df("SELECT id, unit_code, unit_name FROM army_units ORDER BY id;")
                eq_df = run_df("SELECT id, name FROM equipment ORDER BY id;")
                dr_df = run_df("SELECT id, model_name FROM drones ORDER BY id;")
                mc_df = run_df("SELECT id, name FROM machinery ORDER BY id;")

                u_map = {r["full_name"]: int(r["id"]) for _, r in u_df.iterrows()}
                un_map = {f"{r['unit_code']} — {r['unit_name']}": int(r["id"]) for _, r in un_df.iterrows()}
                eq_map = {r["name"]: int(r["id"]) for _, r in eq_df.iterrows()}
                dr_map = {r["model_name"]: int(r["id"]) for _, r in dr_df.iterrows()}
                mc_map = {r["name"]: int(r["id"]) for _, r in mc_df.iterrows()}

                with st.form("form_shipment"):
                    r1, r2, r3 = st.columns(3)
                    with r1:
                        wb = st.text_input("Номер накладної *", value="ТТН-2026-0090")
                    with r2:
                        s_dt = st.date_input("Дата відправлення *", value=date.today())
                    with r3:
                        un_sel = st.selectbox("Підрозділ-отримувач *", list(un_map.keys()))

                    r4, r5, r6 = st.columns(3)
                    with r4:
                        cat_sel = st.selectbox("Категорія майна *", ["Спорядження", "Дрони", "Техніка"])
                    with r5:
                        if cat_sel == "Спорядження":
                            item_sel = st.selectbox("Найменування майна *", list(eq_map.keys()))
                        elif cat_sel == "Дрони":
                            item_sel = st.selectbox("Найменування майна *", list(dr_map.keys()))
                        else:
                            item_sel = st.selectbox("Найменування майна *", list(mc_map.keys()))
                    with r6:
                        qty_val = st.number_input("Кількість *", min_value=1, step=1, value=5)

                    u_sel = st.selectbox("Відповідальний *", list(u_map.keys()))

                    if st.form_submit_button("Оформити відправлення"):
                        conn = get_active_connection()
                        with conn.cursor() as cur:
                            cur.execute(
                                "INSERT INTO shipments (created_by, shipment_date, waybill_number, status) VALUES (%s, %s, %s, 'formed') RETURNING id;",
                                (u_map[u_sel], s_dt, wb.strip()),
                            )
                            sh_id = cur.fetchone()[0]
                            eq_i = eq_map[item_sel] if cat_sel == "Спорядження" else None
                            dr_i = dr_map[item_sel] if cat_sel == "Дрони" else None
                            mc_i = mc_map[item_sel] if cat_sel == "Техніка" else None
                            cur.execute(
                                "INSERT INTO shipment_items (shipment_id, unit_id, equipment_id, drone_id, machinery_id, quantity) VALUES (%s, %s, %s, %s, %s, %s);",
                                (sh_id, un_map[un_sel], eq_i, dr_i, mc_i, int(qty_val)),
                            )
                        conn.commit()
                        log_change(f"Відправлення {wb.strip()} ({item_sel} x{qty_val})")
                        st.success("Відправлення оформлено!")
            except Exception as e:
                st.error(f"Помилка: {e}")

        elif active_tab == "+ Звіт підрозділу":
            st.markdown('<div class="sec-h">Подання звіту підрозділу</div><div class="sec-sub">Фіксація отримання та стану експлуатації переданого спорядження</div><br>', unsafe_allow_html=True)
            try:
                sh_df = run_df("SELECT id, waybill_number, shipment_date FROM shipments ORDER BY id DESC;")
                un_df = run_df("SELECT id, unit_code, unit_name FROM army_units ORDER BY id;")
                eq_df = run_df("SELECT id, name FROM equipment ORDER BY id;")

                sh_map = {f"{r['waybill_number']} від {r['shipment_date']}": int(r["id"]) for _, r in sh_df.iterrows()}
                un_map = {f"{r['unit_code']} — {r['unit_name']}": int(r["id"]) for _, r in un_df.iterrows()}
                eq_map = {r["name"]: int(r["id"]) for _, r in eq_df.iterrows()}

                with st.form("form_report"):
                    c1, c2 = st.columns(2)
                    with c1:
                        sh_sel = st.selectbox("Накладна відправлення *", list(sh_map.keys()))
                    with c2:
                        un_sel = st.selectbox("Підрозділ *", list(un_map.keys()))
                    c3, c4 = st.columns(2)
                    with c3:
                        eq_sel = st.selectbox("Отримане спорядження *", list(eq_map.keys()))
                    with c4:
                        st_u = st.selectbox("Стан використання *", ["in_use", "damaged", "destroyed", "reserve"])
                    det = st.text_area(
                        "Деталі отримання та використання *",
                        value="Майно отримано у повному обсязі, передано на бойові позиції.",
                    )
                    if st.form_submit_button("Зберегти звіт"):
                        exec_sql(
                            "INSERT INTO reports (shipment_id, unit_id, equipment_id, drone_id, machinery_id, report_date, usage_status, usage_details) VALUES (%s, %s, %s, NULL, NULL, %s, %s, %s);",
                            (sh_map[sh_sel], un_map[un_sel], eq_map[eq_sel], date.today(), st_u, det.strip()),
                        )
                        log_change(f"Звіт по {sh_sel}")
                        st.success("Звіт збережено!")
            except Exception as e:
                st.error(f"Помилка: {e}")

    with right_j:
        st.markdown(
            """
            <div class="journal-box">
                <div class="sec-head" style="margin-top:0;">
                    <div style="font-size:13px; font-weight:800; color:#111d16;">ЖУРНАЛ ОСТАННІХ ЗМІН</div>
                    <div class="cnt-pill">Актуально</div>
                </div>
                <div class="sec-sub">Усі внесені через форму записи одразу зберігаються у відповідних таблицях та враховуються під час формування аналітичних звітів.</div>
            """,
            unsafe_allow_html=True,
        )
        if st.session_state["change_log"]:
            for entry in st.session_state["change_log"][:8]:
                st.markdown(f'<div class="journal-empty" style="text-align:left;">• {entry}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="journal-empty">Поки що нових записів у цій сесії не додано.</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)


# ==============================================================================
# 3. ДАНІ ФОНДУ (ТАБЛИЦІ)
# ==============================================================================
elif section == "Дані фонду (таблиці)":
    st.markdown(
        """
        <div class="page-header-row">
            <div>
                <div class="page-title">Дані фонду (таблиці)</div>
                <div class="page-sub">Перегляд усіх 15 реєстрів бази даних фонду зі швидким пошуком за записами</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tables_meta = [
        ("users", "1. Працівники фонду", "Працівники фонду", "Користувачі системи, які оформлюють збори, закупівлі та відправлення на фронт"),
        ("donors", "2. Благодійники", "Благодійники", "Фізичні особи та організації, що роблять внески на підтримку армії"),
        ("fundraising_campaigns", "3. Цільові збори", "Цільові збори", "Відкриті та завершені збори («банки») фонду з цільовою сумою"),
        ("donations", "4. Пожертви", "Пожертви", "Надходження коштів від благодійників на збори та рахунки фонду"),
        ("suppliers", "5. Постачальники", "Постачальники", "Компанії та підприємці, у яких фонд закуповує майно"),
        ("purchases", "6. Закупівлі", "Закупівлі", "Договори та замовлення на закупівлю майна у постачальників"),
        ("donation_purchases", "7. Розподіл пожертв", "Розподіл пожертв", "Спрямування коштів із пожертв на оплату закупівель"),
        ("equipment", "8. Спорядження", "Спорядження", "Амуніція, зв'язок, оптика та інше спорядження"),
        ("drones", "9. Дрони", "Дрони", "Безпілотні літальні апарати різних типів"),
        ("machinery", "10. Техніка", "Техніка", "Автомобільна техніка, генератори та інша техніка"),
        ("purchase_items", "11. Позиції закупівлі", "Позиції закупівлі", "Деталізація товарів та кількостей у договорах закупівлі"),
        ("army_units", "12. Підрозділи армії", "Підрозділи армії", "Військові частини та підрозділи-отримувачі допомоги"),
        ("shipments", "13. Відправлення", "Відправлення", "Накладні та партії передачі майна на фронт"),
        ("shipment_items", "14. Вміст відправлень", "Вміст відправлень", "Розподіл майна по підрозділах у межах відправлень"),
        ("reports", "15. Звіти підрозділів", "Звіти підрозділів", "Звіти про отримання та стан використання переданого майна"),
    ]

    _, srch_col = st.columns([2.2, 1.3])
    with srch_col:
        q_search = st.text_input("Пошук по таблиці", placeholder="🔍 Пошук по таблиці...", label_visibility="collapsed")

    for r_start in range(0, len(tables_meta), 5):
        chunk = tables_meta[r_start : r_start + 5]
        cols = st.columns(len(chunk))
        for idx, (t_sql, t_btn_lbl, _, _) in enumerate(chunk):
            with cols[idx]:
                try:
                    c_val = int(run_df(f"SELECT COUNT(*) AS c FROM {t_sql};")["c"].iloc[0])
                except Exception:
                    c_val = 0
                if st.button(f"{t_btn_lbl}  {c_val}", key=f"tbtn_{t_sql}", use_container_width=True):
                    st.session_state["selected_table"] = t_sql
                    st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    cur_t = st.session_state["selected_table"]
    _, _, cur_h, cur_d = next((x for x in tables_meta if x[0] == cur_t), (cur_t, cur_t, cur_t, ""))

    try:
        df_t = rename_table_cols(run_df(f"SELECT * FROM {cur_t} ORDER BY id;"))

        if q_search.strip():
            m = df_t.astype(str).apply(lambda col: col.str.contains(q_search.strip(), case=False, na=False)).any(axis=1)
            df_t = df_t[m]

        st.markdown(
            f"""
            <div class="sec-head">
                <div>
                    <div class="sec-h">{cur_h}</div>
                    <div class="sec-sub">{cur_d}</div>
                </div>
                <div class="cnt-pill">{len(df_t)} записів</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.dataframe(df_t, use_container_width=True, hide_index=True)
    except Exception as e:
        st.error(f"Помилка читання таблиці `{cur_t}`: {e}")