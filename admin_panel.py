"""Admin dashboard for الطالب الصامد powered 100% by Supabase."""
from __future__ import annotations

import html
from typing import Any

import streamlit as st

from platform_supabase import (
    configured as supabase_configured,
    delete_feedback,
    delete_message,
    fetch_admin_overview,
    list_feedback,
    list_messages,
    render_admin_results,
    update_feedback_status,
    update_message_status,
)

UI = "samed-admin-ui-v9-supabase"


def e(v: Any) -> str:
    return html.escape(str(v or ""))


def n(v: Any) -> int:
    try:
        return max(0, min(100, int(float(str(v).replace("%", "") or 0))))
    except Exception:
        return 0


def css() -> None:
    st.markdown(
        f"""<style>
        @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@500;700;800&display=swap');
        html,body,.stApp{{font-family:Cairo,'Noto Sans Arabic',Tahoma,sans-serif!important;direction:rtl;text-align:right}}
        .stApp{{background:#f3f6f5}}
        [data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stSidebar"]{{display:none!important}}
        .block-container{{max-width:1180px!important;padding-top:1rem!important}}
        .{UI} .hero{{background:linear-gradient(135deg,#173f44,#245e65 58%,#2f7a72);color:#fff;border-radius:24px;padding:24px;box-shadow:0 16px 38px rgba(23,63,68,.2);margin-bottom:14px}}
        .{UI} .hero small{{color:#f5c65a;font-weight:800}}
        .{UI} .hero h2{{margin:7px 0}}
        .{UI} .grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:11px;margin-top:15px}}
        .{UI} .kpi{{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.13);padding:13px;border-radius:15px}}
        .{UI} .kpi span{{display:block;font-size:12px;color:#dce9e6}}
        .{UI} .kpi b{{display:block;font-size:26px;color:#f5c65a}}
        .{UI} .nav{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:12px 0}}
        .{UI} .navcard{{background:#fff;border:1px solid #d7e4e1;border-radius:18px;padding:15px;text-align:center;box-shadow:0 8px 20px rgba(23,63,68,.06)}}
        .{UI} .navcard i{{font-style:normal;font-size:28px;display:block}}
        .{UI} .navcard b{{display:block;margin-top:5px}}
        .{UI} table{{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border-radius:18px;overflow:hidden;margin-bottom:16px}}
        .{UI} th{{background:#173f44;color:#f5c65a;padding:11px;font-size:12px}}
        .{UI} td{{padding:11px;border-bottom:1px solid #e7eeec;font-size:13px}}
        .{UI} .bar{{height:7px;background:#e7efed;border-radius:99px;overflow:hidden;min-width:80px}}
        .{UI} .bar i{{display:block;height:100%;background:linear-gradient(90deg,#245e65,#f5c65a)}}
        .{UI} .item{{background:#fff;border:1px solid #d7e4e1;border-radius:17px;padding:15px;margin:9px 0;box-shadow:0 7px 18px rgba(23,63,68,.05)}}
        .{UI} .tags span{{display:inline-block;background:#eef7f4;color:#245e65;border-radius:999px;padding:3px 8px;margin:3px;font-size:11px}}
        .{UI} .wa-link{{color:#1b6b50;font-weight:700;text-decoration:none}}
        .{UI} .wa-link:hover{{text-decoration:underline}}
        @media(max-width:800px){{.{UI} .grid{{grid-template-columns:1fr 1fr}}.{UI} .nav{{grid-template-columns:1fr}}}}
        </style>""",
        unsafe_allow_html=True,
    )


def login() -> bool:
    if st.session_state.get("admin_ok"):
        return True
    try:
        expected = str(st.secrets.get("admin", {}).get("password") or "")
    except Exception:
        expected = ""
    st.markdown(
        f"""<div class="{UI}"><div class="hero