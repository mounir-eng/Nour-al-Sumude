"""Chapitre 1 — Chimie 3 AS (scientifique) : البناء الإلكتروني للذرة."""

def _s(key, kind, title_ar, total, href, optional=False):
    return {"key": key, "type": kind, "title_ar": title_ar, "total": total, "href": href, "optional": optional}

CHAPTER = {
    "id": "3as-sci-chem-ch01-atomic",
    "order": 1,
    "title_ar": "البناء الإلكتروني للذرة",
    "title_fr": "Structure électronique de l’atome",
    "hub_page": "curriculum/3_as/streams/scientific/chemistry/chapters/ch01_structure_electronique/chemistry-review.html",
    "sections": [
        _s("chemistry12-foundation-atom", "foundation", "مراجعة الأساسيات", 8, "curriculum/3_as/streams/scientific/chemistry/chapters/ch01_structure_electronique/chemistry-foundation.html", True),
        _s("chemistry12-review-unit1", "review", "فهم الدرس", 8, "curriculum/3_as/streams/scientific/chemistry/chapters/ch01_structure_electronique/chemistry-review.html"),
        _s("chemistry12-textbook-unit1", "textbook", "تمارين الكتاب", 30, "curriculum/3_as/streams/scientific/chemistry/chapters/ch01_structure_electronique/chemistry-textbook.html"),
        _s("chemistry12-atomic-structure", "practice", "تدريب إضافي", 15, "curriculum/3_as/streams/scientific/chemistry/chapters/ch01_structure_electronique/chemistry-unit.html"),
    ],
}
