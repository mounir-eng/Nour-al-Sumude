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
    style = (
        "<style>"
        "@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@500;700;800&display=swap');"
        "html,body,.stApp{font-family:Cairo,'Noto Sans Arabic',Tahoma,sans-serif!important;direction:rtl;text-align:right}"
        ".stApp{background:#f3f6f5}"
        "[data-testid='stHeader'],[data-testid='stToolbar'],[data-testid='stSidebar']{display:none!important}"
        ".block-container{max-width:1180px!important;padding-top:1rem!important}"
        f".{UI} .hero{{background:linear-gradient(135deg,#173f44,#245e65 58%,#2f7a72);color:#fff;border-radius:24px;padding:24px;box-shadow:0 16px 38px rgba(23,63,68,.2);margin-bottom:14px}}"
        f".{UI} .hero small{{color:#f5c65a;font-weight:800}}"
        f".{UI} .hero h2{{margin:7px 0}}"
        f".{UI} .grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:11px;margin-top:15px}}"
        f".{UI} .kpi{{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.13);padding:13px;border-radius:15px}}"
        f".{UI} .kpi span{{display:block;font-size:12px;color:#dce9e6}}"
        f".{UI} .kpi b{{display:block;font-size:26px;color:#f5c65a}}"
        f".{UI} .nav{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:12px 0}}"
        f".{UI} .navcard{{background:#fff;border:1px solid #d7e4e1;border-radius:18px;padding:15px;text-align:center;box-shadow:0 8px 20px rgba(23,63,68,.06)}}"
        f".{UI} .navcard i{{font-style:normal;font-size:28px;display:block}}"
        f".{UI} .navcard b{{display:block;margin-top:5px}}"
        f".{UI} table{{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border-radius:18px;overflow:hidden;margin-bottom:16px}}"
        f".{UI} th{{background:#173f44;color:#f5c65a;padding:11px;font-size:12px}}"
        f".{UI} td{{padding:11px;border-bottom:1px solid #e7eeec;font-size:13px}}"
        f".{UI} .bar{{height:7px;background:#e7efed;border-radius:99px;overflow:hidden;min-width:80px}}"
        f".{UI} .bar i{{display:block;height:100%;background:linear-gradient(90deg,#245e65,#f5c65a)}}"
        f".{UI} .item{{background:#fff;border:1px solid #d7e4e1;border-radius:17px;padding:15px;margin:9px 0;box-shadow:0 7px 18px rgba(23,63,68,.05)}}"
        f".{UI} .tags span{{display:inline-block;background:#eef7f4;color:#245e65;border-radius:999px;padding:3px 8px;margin:3px;font-size:11px}}"
        f".{UI} .wa-link{{color:#1b6b50;font-weight:700;text-decoration:none}}"
        f".{UI} .wa-link:hover{{text-decoration:underline}}"
        f"@media(max-width:800px){{.{UI} .grid{{grid-template-columns:1fr 1fr}}.{UI} .nav{{grid-template-columns:1fr}}}}"
        "</style>"
    )
    st.markdown(style, unsafe_allow_html=True)


def login() -> bool:
    if st.session_state.get("admin_ok"):
        return True
    try:
        expected = str(st.secrets.get("admin", {}).get("password") or "")
    except Exception:
        expected = ""
    hero_html = (
        f'<div class="{UI}"><div class="hero">'
        "<small>لوحة الإدارة</small>"
        "<h2>دخول المشرف</h2>"
        "<p>متابعة الطلبة والرسائل وآراء تجربة التعلم عبر Supabase.</p>"
        "</div></div>"
    )
    st.markdown(hero_html, unsafe_allow_html=True)
    if not expected:
        st.warning("أضف كلمة مرور الأدمن في Streamlit Cloud عبر Settings → Secrets.")
        return False
    with st.form("admin_login_v9"):
        pwd = st.text_input("كلمة المرور", type="password")
        ok = st.form_submit_button("دخول", use_container_width=True)
    if ok and pwd == expected:
        st.session_state["admin_ok"] = True
        st.rerun()
    if ok:
        st.error("كلمة المرور غير صحيحة.")
    return False


def feedback_page(status: str) -> None:
    title = "آراء الطلبة الجديدة" if status == "new" else "آراء تمت معالجتها"
    st.markdown(
        f'<div class="{UI}"><div class="hero"><small>تحسين المنصة</small><h2>{e(title)}</h2><p>التجربة الأولى وتقييمات نهاية المراحل من Supabase.</p></div></div>',
        unsafe_allow_html=True,
    )
    if st.button("← العودة إلى الرئيسية", key="back_feedback_" + status):
        st.session_state.admin_view = "home"
        st.rerun()
    if not supabase_configured():
        st.warning("أضف قسم [supabase] إلى Streamlit Secrets.")
        return
    try:
        rows = list_feedback(status)
    except Exception as exc:
        st.error(f"تعذر قراءة الآراء من Supabase: {exc}")
        return
    if not rows:
        st.info("لا توجد تقييمات هنا حاليًا.")
        return
    for r in reversed(rows):
        typ = (
            "التجربة الأولى"
            if r.get("feedback_type") == "first_use"
            else ("نهاية مرحلة · " + str(r.get("stage_title") or ""))
        )
        raw_stars = str(r.get("stars") or "").strip()
        stars = (
            "★" * int(float(raw_stars))
            if raw_stars.replace(".", "", 1).isdigit() and float(raw_stars) > 0
            else ""
        )
        tags = "".join(
            f"<span>{e(x)}</span>"
            for x in [r.get("rating"), r.get("difficulty"), stars, r.get("confidence")]
            if x
        )
        details = " · ".join(
            str(r.get(x) or "") for x in ["likes", "issues", "improvements", "lesson"] if r.get(x)
        )
        card_html = (
            f'<div class="{UI}"><div class="item">'
            f'<b>{e(r.get("student_name"))}</b> · {e(typ)}<br>'
            f'<small>{e(r.get("created_at"))} · الصف {e(r.get("grade"))}</small>'
            f'<div class="tags">{tags}</div>'
            f"<p>{e(details)}</p>"
            f'<p>{e(r.get("note"))}</p>'
            "</div></div>"
        )
        st.markdown(card_html, unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        fid = str(r.get("id") or "")
        if status == "new" and c1.button("تمت المعالجة", key="fb_done_" + fid):
            update_feedback_status(fid, "processed")
            st.rerun()
        if c2.button("حذف", key="fb_del_" + status + "_" + fid):
            delete_feedback(fid)
            st.rerun()


def messages_page(status: str) -> None:
    title = "رسائل التواصل" if status == "new" else "الرسائل المعالجة"
    st.markdown(
        f'<div class="{UI}"><div class="hero"><small>لوحة الإدارة</small><h2>{e(title)}</h2></div></div>',
        unsafe_allow_html=True,
    )
    if st.button("← العودة إلى الرئيسية", key="back_msg_" + status):
        st.session_state.admin_view = "home"
        st.rerun()
    if not supabase_configured():
        st.warning("أضف قسم [supabase] إلى Streamlit Secrets.")
        return
    try:
        rows = list_messages(status)
    except Exception as exc:
        st.error(f"تعذر قراءة الرسائل من Supabase: {exc}")
        return
    if not rows:
        st.info("لا توجد رسائل هنا حاليًا.")
        return
    for r in reversed(rows):
        msg_html = (
            f'<div class="{UI}"><div class="item">'
            f'<b>{e(r.get("name"))}</b> · {e(r.get("subject"))}<br>'
            f'<small>{e(r.get("created_at"))}</small>'
            f'<p>{e(r.get("message"))}</p>'
            "</div></div>"
        )
        st.markdown(msg_html, unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        mid = str(r.get("id") or "")
        if status == "new" and c1.button("تمت المعالجة", key="msg_done_" + mid):
            update_message_status(mid, "processed")
            st.rerun()
        if c2.button("حذف", key="msg_del_" + status + "_" + mid):
            delete_message(mid)
            st.rerun()


def render_admin_panel() -> None:
    css()
    if not login():
        return
    view = st.session_state.get("admin_view", "home")
    if view == "feedback":
        feedback_page("new")
        return
    if view == "feedback_done":
        feedback_page("processed")
        return
    if view == "messages":
        messages_page("new")
        return

    if not supabase_configured():
        st.warning("أضف قسم [supabase] في Streamlit Secrets لتشغيل لوحة الإدارة.")
        return

    try:
        students, detail_rows = fetch_admin_overview()
        feedback = list_feedback("new")
        messages = list_messages("new")
    except Exception as exc:
        st.error(f"تعذر قراءة Supabase: {exc}")
        return

    avg = round(sum(n(x.get("progress")) for x in students) / len(students)) if students else 0
    panel_html = (
        f'<div class="{UI}">'
        '<div class="hero">'
        "<small>لوحة الإدارة · الطالب الصامد (Supabase)</small>"
        "<h2>متابعة التعلم وتطوير تجربة الطلبة</h2>"
        "<p>إحصائيات مباشرة، أرقام الواتساب، تقدم الطلبة، والآراء والرسائل من قاعدة بيانات واحدة.</p>"
        '<div class="grid">'
        f'<div class="kpi"><span>الطلبة</span><b>{len(students)}</b></div>'
        f'<div class="kpi"><span>متوسط التقدم</span><b>{avg}%</b></div>'
        f'<div class="kpi"><span>آراء جديدة</span><b>{len(feedback)}</b></div>'
        f'<div class="kpi"><span>رسائل جديدة</span><b>{len(messages)}</b></div>'
        "</div>"
        "</div>"
        '<div class="nav">'
        '<div class="navcard"><i>💬</i><b>آراء الطلبة</b><small>تقييم التجربة والمراحل</small></div>'
        '<div class="navcard"><i>✅</i><b>الآراء المعالجة</b><small>سجل التحسينات</small></div>'
        '<div class="navcard"><i>✉️</i><b>رسائل التواصل</b><small>طلبات واستفسارات</small></div>'
        "</div>"
        "</div>"
    )
    st.markdown(panel_html, unsafe_allow_html=True)

    a, b, c = st.columns(3)
    if a.button("فتح آراء الطلبة", use_container_width=True):
        st.session_state.admin_view = "feedback"
        st.rerun()
    if b.button("فتح الآراء المعالجة", use_container_width=True):
        st.session_state.admin_view = "feedback_done"
        st.rerun()
    if c.button("فتح رسائل التواصل", use_container_width=True):
        st.session_state.admin_view = "messages"
        st.rerun()

    rows_html = ""
    for s in students:
        pct = n(s.get("progress"))
        phone_val = str(s.get("phone") or "—")
        wa_url = s.get("whatsapp_url")
        wa_cell = (
            f'{e(phone_val)}<br><a class="wa-link" href="{e(wa_url)}" target="_blank">واتساب</a>'
            if wa_url
            else e(phone_val)
        )
        rows_html += (
            "<tr>"
            f"<td><b>{e(s.get('name'))}</b><br><small>{e(s.get('email'))}</small></td>"
            f"<td>{wa_cell}</td>"
            f"<td>{e(s.get('grade'))}</td>"
            f"<td>{e(s.get('subjects'))}</td>"
            f'<td><div class="bar"><i style="width:{pct}%"></i></div>{pct}%</td>'
            f"<td>{e(s.get('last_seen'))}</td>"
            "</tr>"
        )

    table_html = (
        "<p>لا توجد حسابات طلبة في Supabase بعد.</p>"
        if not rows_html
        else (
            "<table><thead><tr>"
            "<th>الطالب</th><th>الواتساب</th><th>الصف</th><th>المواد</th><th>التقدم</th><th>آخر نشاط</th>"
            "</tr></thead><tbody>"
            + rows_html
            + "</tbody></table>"
        )
    )
    st.markdown(f'<div class="{UI}">{table_html}</div>', unsafe_allow_html=True)
    render_admin_results(detail_rows)