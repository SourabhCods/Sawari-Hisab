import sqlite3
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from service import conclude_summary


DB_PATH = Path("rideDetails.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS rideDetails(
                id INTEGER PRIMARY KEY,
                pickup_location TEXT,
                drop_location TEXT,
                fare FLOAT,
                miscellaneous FLOAT
            )
            """
        )


def load_rides():
    with get_connection() as conn:
        return pd.read_sql_query(
            """
            SELECT
                id,
                pickup_location,
                drop_location,
                fare,
                miscellaneous,
                fare - miscellaneous AS profit
            FROM rideDetails
            ORDER BY id DESC
            """,
            conn,
        )


def add_ride(pickup_location, drop_location, fare, miscellaneous):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO rideDetails (pickup_location, drop_location, fare, miscellaneous)
            VALUES (?, ?, ?, ?)
            """,
            (pickup_location, drop_location, fare, miscellaneous),
        )


def update_ride(ride_id, pickup_location, drop_location, fare, miscellaneous):
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE rideDetails
            SET pickup_location = ?, drop_location = ?, fare = ?, miscellaneous = ?
            WHERE id = ?
            """,
            (pickup_location, drop_location, fare, miscellaneous, ride_id),
        )


def delete_ride(ride_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM rideDetails WHERE id = ?", (ride_id,))


def save_ai_summary(raw_text):
    with get_connection() as conn:
        cursor = conn.cursor()
        result = conclude_summary(raw_text, cursor)
        conn.commit()
        return result


def metric_value(value):
    return f"Rs {value:,.0f}"


def queue_notification(message, level="success"):
    st.session_state["notification"] = {
        "message": message,
        "level": level,
    }


def show_notification():
    notification = st.session_state.pop("notification", None)
    if not notification:
        return

    show_side_popup(notification["message"], notification["level"])


def show_side_popup(message, level="success"):
    styles = {
        "success": {
            "background": "#dcfce7",
            "border": "#16a34a",
            "text": "#14532d",
            "icon": "check_circle",
            "title": "Success",
        },
        "error": {
            "background": "#fee2e2",
            "border": "#dc2626",
            "text": "#7f1d1d",
            "icon": "error",
            "title": "Error",
        },
        "warning": {
            "background": "#fef3c7",
            "border": "#f59e0b",
            "text": "#78350f",
            "icon": "warning",
            "title": "Check",
        },
        "info": {
            "background": "#dbeafe",
            "border": "#2563eb",
            "text": "#1e3a8a",
            "icon": "info",
            "title": "Info",
        },
    }
    style = styles.get(level, styles["info"])

    st.markdown(
        f"""
        <link href="https://fonts.googleapis.com/icon?family=Material+Icons" rel="stylesheet">
        <div class="side-popup side-popup-{level}">
            <span class="material-icons side-popup-icon">{style["icon"]}</span>
            <div>
                <div class="side-popup-title">{style["title"]}</div>
                <div class="side-popup-message">{escape(message)}</div>
            </div>
        </div>
        <style>
            .side-popup {{
                position: fixed;
                top: 5.25rem;
                right: 1.25rem;
                z-index: 999999;
                width: min(360px, calc(100vw - 2.5rem));
                padding: 0.9rem 1rem;
                border: 2px solid {style["border"]};
                border-radius: 8px;
                background: {style["background"]};
                color: {style["text"]};
                box-shadow: 0 12px 34px rgba(0, 0, 0, 0.18);
                font-weight: 700;
                display: flex;
                gap: 0.75rem;
                align-items: flex-start;
                animation: popupLifecycle 4s ease forwards;
                pointer-events: none;
            }}

            .side-popup-icon {{
                font-size: 1.55rem;
                line-height: 1;
                margin-top: 0.05rem;
            }}

            .side-popup-title {{
                font-size: 0.82rem;
                text-transform: uppercase;
                letter-spacing: 0.04em;
                margin-bottom: 0.25rem;
            }}

            .side-popup-message {{
                font-size: 0.98rem;
                line-height: 1.35;
            }}

            @keyframes popupLifecycle {{
                0% {{
                    opacity: 0;
                    transform: translateX(24px);
                }}
                8% {{
                    opacity: 1;
                    transform: translateX(0);
                }}
                82% {{
                    opacity: 1;
                    transform: translateX(0);
                }}
                100% {{
                    opacity: 0;
                    transform: translateX(24px);
                    visibility: hidden;
                }}
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


init_db()
st.set_page_config(page_title="Sawari Hisab", page_icon="RS", layout="wide")
show_notification()

st.title("Sawari Hisab")
st.caption("Apni rides, kamai, kharcha aur bachat ka simple record.")

df = load_rides()
total_fare = float(df["fare"].sum()) if not df.empty else 0
total_expense = float(df["miscellaneous"].sum()) if not df.empty else 0
total_profit = float(df["profit"].sum()) if not df.empty else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Rides", len(df))
col2.metric("Kul Kamai", metric_value(total_fare))
col3.metric("Kul Kharcha", metric_value(total_expense))
col4.metric("Bachat", metric_value(total_profit))

tab_add, tab_records, tab_growth = st.tabs(
    ["Nayi Entry", "Record Sambhale", "Growth Graph"]
)

with tab_add:
    left, right = st.columns([1, 1])

    with left:
        st.subheader("Bol kar ya likh kar entry")
        raw_text = st.text_area(
            "Har ride ko alag line me likho",
            placeholder=(
                "Bhajanpura to Kishan Ganj fare 180 raste mai CNG 100\n"
                "Kishan Ganj to Karol Bagh fare 20 each sawari, 2 log"
            ),
            height=180,
        )

        if st.button("AI se entry banao", type="primary", width="stretch"):
            if raw_text.strip():
                try:
                    save_ai_summary(raw_text)
                    queue_notification("AI se ride entry save ho gayi.", "success")
                    st.rerun()
                except Exception as exc:
                    queue_notification(f"AI entry save nahi hui: {exc}", "error")
                    st.rerun()
            else:
                show_side_popup("Pehle ride ka text likho.", "warning")

    with right:
        st.subheader("Manual entry")
        with st.form("manual_add_form", clear_on_submit=True):
            pickup = st.text_input("Pickup jagah")
            drop = st.text_input("Drop jagah")
            fare = st.number_input("Kiraya / Fare", min_value=0.0, step=10.0)
            miscellaneous = st.number_input("Kharcha", min_value=0.0, step=10.0)
            submitted = st.form_submit_button("Entry save karo", width="stretch")

        if submitted:
            if pickup.strip() and drop.strip():
                add_ride(pickup.strip(), drop.strip(), fare, miscellaneous)
                queue_notification("Manual ride entry save ho gayi.", "success")
                st.rerun()
            else:
                show_side_popup("Pickup aur drop jagah zaroor likho.", "warning")

with tab_records:
    st.subheader("Saari entries")

    if df.empty:
        st.info("Abhi koi record nahi hai. Nayi entry se shuru karo.")
    else:
        st.dataframe(
            df,
            width="stretch",
            hide_index=True,
            column_config={
                "id": "ID",
                "pickup_location": "Pickup",
                "drop_location": "Drop",
                "fare": st.column_config.NumberColumn("Fare", format="Rs %.0f"),
                "miscellaneous": st.column_config.NumberColumn("Kharcha", format="Rs %.0f"),
                "profit": st.column_config.NumberColumn("Bachat", format="Rs %.0f"),
            },
        )

        selected_id = st.selectbox(
            "Edit ya delete karne ke liye ID chuno",
            df["id"].tolist(),
        )
        selected = df[df["id"] == selected_id].iloc[0]

        with st.form("edit_form"):
            edit_pickup = st.text_input("Pickup", selected["pickup_location"])
            edit_drop = st.text_input("Drop", selected["drop_location"])
            edit_fare = st.number_input(
                "Fare",
                min_value=0.0,
                value=float(selected["fare"]),
                step=10.0,
            )
            edit_misc = st.number_input(
                "Kharcha",
                min_value=0.0,
                value=float(selected["miscellaneous"]),
                step=10.0,
            )
            save_changes = st.form_submit_button("Badlav save karo")

        delete_changes = st.button("Entry delete karo", type="secondary")

        if save_changes:
            if edit_pickup.strip() and edit_drop.strip():
                update_ride(
                    selected_id,
                    edit_pickup.strip(),
                    edit_drop.strip(),
                    edit_fare,
                    edit_misc,
                )
                queue_notification("Ride record update ho gaya.", "success")
                st.rerun()
            else:
                show_side_popup("Pickup aur drop jagah empty nahi ho sakti.", "warning")

        if delete_changes:
            delete_ride(selected_id)
            queue_notification("Ride record delete ho gaya.", "success")
            st.rerun()

with tab_growth:
    st.subheader("Kamai aur bachat ka graph")

    if df.empty:
        st.info("Graph ke liye pehle kuch entries add karo.")
    else:
        chart_df = df.sort_values("id").copy()
        chart_df["ride"] = chart_df["id"].astype(str)

        st.line_chart(
            chart_df,
            x="ride",
            y=["fare", "miscellaneous", "profit"],
            width="stretch",
        )

        st.bar_chart(
            chart_df,
            x="ride",
            y="profit",
            width="stretch",
        )
