"""Integration for student accounts, progress snapshots, feedback, messages, and admin dashboard on Supabase."""
from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timezone
from urllib.parse import quote
from urllib.request import Request, urlopen

import streamlit as st

from supabase_service import _call, admin_rows, cfg, register_student, sign_in

_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def configured() -> bool:
    try:
        c = st.secrets.get("supabase", {})
        return bool(
            c.get("url")
            and (c.get("publishable_key") or c.get("anon_key"))
            and (c.get("secret_key") or c.get("service_role_key"))
        )
    except Exception:
        return False


def valid_email(email: str) -> bool:
    return bool(_EMAIL_RE.fullmatch(str(email or "").strip()))


def safe_error(result: dict | None) -> str:
    code = str((result or {}).get("code") or (result or {}).get("error_code") or "")
    if code in {"email_exists", "user_already_exists"}:
        return "هذا البريد مسجل بالفعل. استخدم تسجيل الدخول."
    return "تعذر حفظ الحساب في Supabase. تحقق من إعدادات Secrets والجداول، ثم حاول مجددًا."


def _normalize_phone(phone: str | None) -> str:
    return str(phone or "").strip()


def _whatsapp_url(phone: str | None) -> str | None:
    digits = re.sub(r"\D+", "", str(phone or ""))
    return f"https://wa.me/{digits}" if digits else None


def authenticate(email: str, password: str) -> dict:
    ok, result = sign_in(email, password)
    if not ok:
        raise ValueError("تعذر الدخول: تحقق من البريد وكلمة المرور وتفعيل الحساب.")
    token = result["access_token"]
    uid = result["user"]["id"]
    status, rows = _call(
        "GET",
        "/rest/v1/student_profiles",
        token=token,
        query="?id=eq." + quote(str(uid)) + "&select=*",
    )
    if status not in range(200, 300) or not rows:
        raise ValueError("الحساب موجود لكن ملف الطالب غير موجود؛ راجع إدارة المنصة.")
    row = rows[0]
    st.session_state["_supabase_session"] = result
    return {
        "id": uid,
        "name": row.get("full_name", ""),
        "email": row.get("email") or email,
        "phone": _normalize_phone(row.get("phone")),
        "grade": row.get("grade", 7),
        "grades": row.get("grades") or [row.get("grade", 7)],
        "subjects": row.get("subjects") or ["phys", "chem"],
        "mode": "supabase",
        "firstFeedbackDone": False,
        "feedbackStages": [],
        "feedbackBonus": 0,
    }


def save_account(old: dict, raw: dict) -> dict:
    email = str(raw.get("email", "")).strip().lower()
    password = str(raw.get("password", ""))
    phone = _normalize_phone(raw.get("phone") or old.get("phone"))
    if not valid_email(email):
        raise ValueError("أدخل بريدًا إلكترونيًا صحيحًا؛ ستستخدمه لدخول التطبيق.")
    raw_grades = raw.get("grades") or [raw.get("grade", 7)]
    grades = [int(g) for g in raw_grades if str(g).isdigit() and int(g) in range(6, 13)]
    if not grades:
        grades = [7]
    subjects = raw.get("subjects") or ["phys", "chem"]
    row = {
        "full_name": str(raw.get("name") or old.get("name") or "").strip(),
        "phone": phone or None,
        "grade": grades[0],
        "grades": grades,
        "subjects": subjects,
        "email": email,
    }
    session = st.session_state.get("_supabase_session") or {}
    if old.get("mode") == "supabase" and session.get("user", {}).get("id") == old.get("id"):
        if email != old.get("email"):
            raise ValueError("لا تغيّر البريد من تعديل الملف؛ أبقه كما هو حاليًا.")
        status, result = _call(
            "PATCH",
            "/rest/v1/student_profiles",
            row,
            admin=True,
            query="?id=eq." + quote(str(old["id"])),
        )
        if status not in range(200, 300):
            raise ValueError(safe_error(result))
        if password:
            status, result = _call(
                "PUT",
                "/auth/v1/admin/users/" + str(old["id"]),
                {"password": password},
                admin=True,
            )
            if status not in range(200, 300):
                raise ValueError("تم تحديث البيانات لكن تعذر تغيير كلمة المرور.")
        return {
            **old,
            "name": row["full_name"],
            "phone": phone,
            "grade": row["grade"],
            "grades": grades,
            "subjects": subjects,
        }
    if len(password) < 8:
        raise ValueError("استخدم كلمة مرور من 8 أحرف على الأقل.")
    ok, _result = register_student(email, password, row)
    if not ok:
        raise ValueError(
            "تعذر التسجيل. قد يكون البريد مستخدمًا؛ جرّب تسجيل الدخول. وإلا راجع إعدادات Supabase."
        )
    return authenticate(email, password)


def save_web_progress(profile: dict, percent: int, completed: int, total: int, stages: object) -> None:
    if profile.get("mode") != "supabase":
        return
    session = st.session_state.get("_supabase_session") or {}
    if session.get("user", {}).get("id") != profile.get("id"):
        return
    signature = (int(percent), int(completed), int(total), str(stages))
    if st.session_state.get("_web_sync_signature") == signature:
        return
    device = st.session_state.setdefault("_web_device", str(uuid.uuid4()))
    now = datetime.now(timezone.utc).isoformat()
    body = {
        "student_id": profile["id"],
        "device_id": device,
        "unit_id": "website_overall",
        "percent": int(percent),
        "completed": int(completed),
        "total": int(total),
        "client_updated_at": now,
        "server_updated_at": now,
        "payload": {"source": "website", "stages": stages},
    }
    base, _public, secret = cfg()
    headers = {
        "apikey": secret,
        "Content-Type": "application/json",
        "Prefer": "resolution=merge-duplicates,return=minimal",
    }
    if not str(secret).startswith("sb_secret_"):
        headers["Authorization"] = "Bearer " + str(secret)
    req = Request(
        base + "/rest/v1/progress_snapshots?on_conflict=student_id,device_id,unit_id",
        data=json.dumps(body).encode(),
        headers=headers,
        method="POST",
    )
    with urlopen(req, timeout=15):
        pass
    st.session_state["_web_sync_signature"] = signature


def submit_feedback(payload: dict) -> bool:
    if not configured():
        return False
    row = {
        "student_name": str(payload.get("student_name") or "طالب").strip(),
        "grade": str(payload.get("grade") or "").strip(),
        "feedback_type": str(payload.get("feedback_type") or "first_use").strip(),
        "stage_title": str(payload.get("stage_title") or "").strip(),
        "rating": str(payload.get("rating") or "").strip(),
        "difficulty": str(payload.get("difficulty") or "").strip(),
        "stars": payload.get("stars") if payload.get("stars") not in (None, "") else 0,
        "confidence": str(payload.get("confidence") or "").strip(),
        "likes": str(payload.get("likes") or "").strip(),
        "issues": str(payload.get("issues") or "").strip(),
        "improvements": str(payload.get("improvements") or "").strip(),
        "lesson": str(payload.get("lesson") or "").strip(),
        "note": str(payload.get("note") or "").strip(),
        "status": "new",
    }
    status, _res = _call("POST", "/rest/v1/student_feedback", row, admin=True)
    return status in range(200, 300)


def list_feedback(status: str = "new") -> list[dict]:
    rows = admin_rows("student_feedback") or []
    filtered = [r for r in rows if str(r.get("status") or "new") == status]
    return sorted(filtered, key=lambda r: str(r.get("created_at") or ""))


def update_feedback_status(feedback_id: str, status: str) -> None:
    if not feedback_id:
        return
    _call(
        "PATCH",
        "/rest/v1/student_feedback",
        {"status": status},
        admin=True,
        query="?id=eq." + quote(str(feedback_id)),
    )


def delete_feedback(feedback_id: str) -> None:
    if not feedback_id:
        return
    _call(
        "DELETE",
        "/rest/v1/student_feedback",
        admin=True,
        query="?id=eq." + quote(str(feedback_id)),
    )


def submit_message(name: str, subject: str, message: str) -> bool:
    if not configured():
        return False
    row = {
        "name": str(name or "").strip(),
        "subject": str(subject or "").strip(),
        "message": str(message or "").strip(),
        "status": "new",
    }
    status, _res = _call("POST", "/rest/v1/contact_messages", row, admin=True)
    return status in range(200, 300)


def list_messages(status: str = "new") -> list[dict]:
    rows = admin_rows("contact_messages") or []
    filtered = [r for r in rows if str(r.get("status") or "new") == status]
    return sorted(filtered, key=lambda r: str(r.get("created_at") or ""))


def update_message_status(message_id: str, status: str) -> None:
    if not message_id:
        return
    _call(
        "PATCH",
        "/rest/v1/contact_messages",
        {"status": status},
        admin=True,
        query="?id=eq." + quote(str(message_id)),
    )


def delete_message(message_id: str) -> None:
    if not message_id:
        return
    _call(
        "DELETE",
        "/rest/v1/contact_messages",
        admin=True,
        query="?id=eq." + quote(str(message_id)),
    )


def fetch_admin_overview() -> tuple[list[dict], list[dict]]:
    profiles = admin_rows("student_profiles") or []
    snapshots = admin_rows("progress_snapshots") or []

    latest_by_student: dict[str, dict] = {}
    for snap in snapshots:
        sid = str(snap.get("student_id") or "")
        if not sid:
            continue
        prev = latest_by_student.get(sid)
        if not prev or str(snap.get("server_updated_at") or "") > str(prev.get("server_updated_at") or ""):
            latest_by_student[sid] = snap

    student_rows: list[dict] = []
    for p in profiles:
        sid = str(p.get("id") or "")
        snap = latest_by_student.get(sid) or {}
        phone = _normalize_phone(p.get("phone"))
        grades = p.get("grades") or ([p.get("grade")] if p.get("grade") is not None else [])
        subjects = p.get("subjects") or []
        student_rows.append(
            {
                "id": sid,
                "name": p.get("full_name", ""),
                "email": p.get("email", ""),
                "phone": phone or "—",
                "whatsapp_url": _whatsapp_url(phone),
                "grade": ", ".join(map(str, grades)) if grades else "—",
                "subjects": ", ".join(map(str, subjects)) if subjects else "—",
                "progress": snap.get("percent", 0),
                "completed": snap.get("completed", 0),
                "total": snap.get("total", 0),
                "unit_id": snap.get("unit_id", "لم تصل نتائج بعد"),
                "last_seen": snap.get("server_updated_at") or p.get("updated_at") or p.get("created_at") or "—",
            }
        )

    detail_rows: list[dict] = []
    for p in profiles:
        sid = str(p.get("id") or "")
        phone = _normalize_phone(p.get("phone"))
        grades = p.get("grades") or ([p.get("grade")] if p.get("grade") is not None else [])
        matches = [s for s in snapshots if str(s.get("student_id") or "") == sid]
        for r in matches or [{}]:
            detail_rows.append(
                {
                    "الطالب": p.get("full_name", ""),
                    "البريد": p.get("email", ""),
                    "الواتساب": phone or "—",
                    "رابط واتساب": _whatsapp_url(phone),
                    "الصفوف": ", ".join(map(str, grades)) if grades else "—",
                    "الوحدة": r.get("unit_id", "لم تصل نتائج بعد"),
                    "التقدم %": r.get("percent", 0),
                    "المكتمل": r.get("completed", 0),
                    "الإجمالي": r.get("total", 0),
                    "آخر مزامنة": r.get("server_updated_at", "—"),
                }
            )

    return student_rows, detail_rows


def render_admin_results(detail_rows: list[dict] | None = None) -> None:
    st.subheader("تفاصيل تقدم الطلبة وحسابات Supabase")
    if detail_rows is None:
        if not configured():
            st.warning("أضف قسم [supabase] إلى Streamlit Secrets.")
            return
        try:
            _, detail_rows = fetch_admin_overview()
        except Exception as exc:
            st.error(f"تعذر قراءة Supabase: {exc}")
            return

    if not detail_rows:
        st.info("لا توجد حسابات أو نتائج مسجلة في Supabase بعد.")
        return

    st.dataframe(
        detail_rows,
        hide_index=True,
        use_container_width=True,
        column_config={
            "رابط واتساب": st.column_config.LinkColumn("رابط واتساب", display_text="فتح واتساب"),
        },
    )
```[cite: 6]

---

### 2. ملف `admin_panel.py`

```python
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
        f"""<div class="{UI}"><div class="hero"><small>لوحة الإدارة</small><h2>دخول المشرف</h2><p>متابعة الطلبة والرسائل وآراء تجربة التعلم عبر Supabase.</p></div></div>""",
        unsafe_allow_html=True,
    )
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
        f"""<div class="{UI}"><div class="hero"><small>تحسين المنصة</small><h2>{title}</h2><p>التجربة الأولى وتقييمات نهاية المراحل من Supabase.</p></div></div>""",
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
        stars = ("★" * int(float(raw_stars))) if raw_stars.replace(".", "", 1).isdigit() and float(raw_stars) > 0 else ""
        tags = "".join(
            f"<span>{e(x)}</span>"
            for x in [r.get("rating"), r.get("difficulty"), stars, r.get("confidence")]
            if x
        )
        details = " · ".join(
            str(r.get(x) or "") for x in ["likes", "issues", "improvements", "lesson"] if r.get(x)
        )
        st.markdown(
            f"""<div class="{UI}"><div class="item"><b>{e(r.get("student_name"))}</b> · {e(typ)}<br><small>{e(r.get("created_at"))} · الصف {e(r.get("grade"))}</small><div class="tags">{tags}</div><p>{e(details)}</p><p>{e(r.get("note"))}</p></div></div>""",
            unsafe_allow_html=True,
        )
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
        f"""<div class="{UI}"><div class="hero"><small>لوحة الإدارة</small><h2>{title}</h2></div></div>""",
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
        st.markdown(
            f"""<div class="{UI}"><div class="item"><b>{e(r.get("name"))}</b> · {e(r.get("subject"))}<br><small>{e(r.get("created_at"))}</small><p>{e(r.get("message"))}</p></div></div>""",
            unsafe_allow_html=True,
        )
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
    st.markdown(
        f"""<div class="{UI}">
        <div class="hero">
            <small>لوحة الإدارة · الطالب الصامد (Supabase)</small>
            <h2>متابعة التعلم وتطوير تجربة الطلبة</h2>
            <p>إحصائيات مباشرة، أرقام الواتساب، تقدم الطلبة، والآراء والرسائل من قاعدة بيانات واحدة.</p>
            <div class="grid">
                <div class="kpi"><span>الطلبة</span><b>{len(students)}</b></div>
                <div class="kpi"><span>متوسط التقدم</span><b>{avg}%</b></div>
                <div class="kpi"><span>آراء جديدة</span><b>{len(feedback)}</b></div>
                <div class="kpi"><span>رسائل جديدة</span><b>{len(messages)}</b></div>
            </div>
        </div>
        <div class="nav">
            <div class="navcard"><i>💬</i><b>آراء الطلبة</b><small>تقييم التجربة والمراحل</small></div>
            <div class="navcard"><i>✅</i><b>الآراء المعالجة</b><small>سجل التحسينات</small></div>
            <div class="navcard"><i>✉️</i><b>رسائل التواصل</b><small>طلبات واستفسارات</small></div>
        </div>
        </div>""",
        unsafe_allow_html=True,
    )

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
            f'<tr>'
            f'<td><b>{e(s.get("name"))}</b><br><small>{e(s.get("email"))}</small></td>'
            f'<td>{wa_cell}</td>'
            f'<td>{e(s.get("grade"))}</td>'
            f'<td>{e(s.get("subjects"))}</td>'
            f'<td><div class="bar"><i style="width:{pct}%"></i></div>{pct}%</td>'
            f'<td>{e(s.get("last_seen"))}</td>'
            f'</tr>'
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
```[cite: 6, 7]

---

### ملاحظة أخيرة للتأكد
* تأكد من تنفيذ سكربت إنشاء جداول `student_profiles` (مع عمود `phone`)، `progress_snapshots`، `student_feedback`، و`contact_messages` في **SQL Editor** داخل Supabase.
* إذا أردت، أرفق **`app.py`** لكي أربط لك زر/نموذج إرسال التقييم ورسائل التواصل مباشرة بدالتَي `submit_feedback` و`submit_message` المضافتين في `platform_supabase.py`.