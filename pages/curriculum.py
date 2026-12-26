import sys
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import curriculum as c

PAGES = {
    "3as-sci-phys-ch01-momentum": [("مدخل تأسيسي", "pages/physics_foundation.py"), ("مراجعة الوحدة", "pages/physics_unit_review.py"), ("تمارين الكتاب", "pages/physics_textbook_exercises.py")],
    "3as-sci-chem-ch01-atomic": [("مدخل تأسيسي", "pages/chemistry_foundation.py"), ("مراجعة الوحدة", "pages/chemistry_unit_review.py"), ("تمارين الكتاب", "pages/chemistry_textbook_exercises.py"), ("تدريب إضافي", "pages/chemistry_unit_1.py")],
}

st.title("المنهاج حسب الصف والفرع")
levels = {x["id"]: x["label"] for x in c.list_levels()}
level = st.selectbox("الصف", list(levels), index=len(levels) - 1, format_func=levels.get)
streams = {x["id"]: x["title_ar"] for x in c.list_streams(level)}
stream = st.selectbox("الفرع", list(streams), index=list(streams).index("scientific"), format_func=streams.get) if streams else None
for m in c.list_subjects_for_student(level, stream):
    st.subheader(f"{m.get('icon', '')} {m['title_ar']}")
    chapters = c.load_chapters(level, m["id"], m.get("stream"))
    if not chapters:
        st.caption("قريبًا")
    for ch in chapters:
        st.markdown(f"**{ch['title_ar']}**")
        for label, page in PAGES.get(ch["id"], []):
            st.page_link(page, label=label)
