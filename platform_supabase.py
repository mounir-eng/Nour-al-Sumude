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
        raise ValueError("Adkhil baridan iliktruniyan sahihan; satastakhdimuhu li-dukhoul al-tatbiq.")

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
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    session = st.session_state.get("_supabase_session") or {}
    if old.get("mode") == "supabase" and session.get("user", {}).get("id") == old.get("id"):
        if email != old.get("email"):
            raise ValueError("La tughayyir al-barid min ta3dil al-milaf; abqihi kama huwa haliyan.")
        update_row = {k: v for k, v in row.items() if k != "created_at"}
        status, result = _call(
            "PATCH",
            "/rest/v1/student_profiles",
            update_row,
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
                raise ValueError("Tam tahdith al-bayanat lakin ta3adhdhara taghyir kalimat al-murur.")
        return {
            **old,
            "name": row["full_name"],
            "phone": phone,
            "grade": row["grade"],
            "grades": grades,
            "subjects": subjects,
        }

    if len(password) < 8:
        raise ValueError("Istakhdim kalimat murur min 8 ahruf 3ala al-aqall.")

    ok, err_or_uid = register_student(email, password, row)
    if not ok:
        raise ValueError(f"Ta3adhdhara al-tasjil: {err_or_uid}")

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
