"""Chimie — 3 AS (scientifique) — Chapitre 02 : Acides et bases."""

def _s(key, kind, title_ar, total, href, optional=False):
    return {"key": key, "type": kind, "title_ar": title_ar, "total": total, "href": href, "optional": optional}

CHAPTER = {
    "id": "3as-sci-chem-ch02-acids",
    "order": 2,
    "title_ar": "الحموض والقواعد",
    "title_fr": "Acides et bases",
    "hub_page": "curriculum/3_as/streams/scientific/chemistry/chapters/ch02_acides_bases/chemistry-review.html",
    "sections": [
        _s("chemistry12-foundation-acids", "foundation", "مراجعة الأساسيات", 8, "curriculum/3_as/streams/scientific/chemistry/chapters/ch02_acides_bases/chemistry-foundation.html", True),
        _s("chemistry12-review-acids", "review", "فهم الدرس", 9, "curriculum/3_as/streams/scientific/chemistry/chapters/ch02_acides_bases/chemistry-review.html"),
        _s("chemistry12-textbook-acids", "textbook", "تمارين الكتاب", 26, "curriculum/3_as/streams/scientific/chemistry/chapters/ch02_acides_bases/chemistry-textbook.html"),
        _s("chemistry12-acids-bases", "practice", "تدريب إضافي", 15, "curriculum/3_as/streams/scientific/chemistry/chapters/ch02_acides_bases/chemistry-unit.html"),
    ],
}
