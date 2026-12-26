"""Auto-discovery registry for Nour-al-Sumude v3 (Palestinian Education System).

Structure:
  curriculum/
    <level>/                 # 1_as, 2_as, 3_as
      common/                # المواد المشتركة (Tronc commun)
        <subject>/
          manifest.py
          chapters/ch*.py
      streams/               # الفروع / المسارات (Filières)
        <stream>/            # scientific, literary, entrepreneurship, sharia, industrial
          <subject>/
            manifest.py
            chapters/ch*.py
"""
from __future__ import annotations

import importlib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent

LEVEL_LABELS = {
    "1_as": "1 AS — الصف العاشر",
    "2_as": "2 AS — الصف الحادي عشر",
    "3_as": "3 AS — الصف الثاني عشر (التوجيهي)"
}
SUBJECT_CATALOG = {
    "arabic": {
        "id": "arabic",
        "title_ar": "اللغة العربية",
        "title_fr": "Langue Arabe",
        "icon": "📖"
    },
    "islamic": {
        "id": "islamic",
        "title_ar": "التربية الإسلامية",
        "title_fr": "Éducation Islamique",
        "icon": "🕌"
    },
    "christian_ed": {
        "id": "christian_ed",
        "title_ar": "التربية المسيحية",
        "title_fr": "Éducation Chrétienne",
        "icon": "✝️"
    },
    "english": {
        "id": "english",
        "title_ar": "اللغة الإنجليزية",
        "title_fr": "Langue Anglaise",
        "icon": "🇬🇧"
    },
    "math": {
        "id": "math",
        "title_ar": "الرياضيات",
        "title_fr": "Mathématiques",
        "icon": "📐"
    },
    "physics": {
        "id": "physics",
        "title_ar": "الفيزياء",
        "title_fr": "Physique",
        "icon": "⚛️"
    },
    "chemistry": {
        "id": "chemistry",
        "title_ar": "الكيمياء",
        "title_fr": "Chimie",
        "icon": "🧪"
    },
    "biology": {
        "id": "biology",
        "title_ar": "العلوم الحياتية (الأحياء)",
        "title_fr": "Sciences de la vie (Biologie)",
        "icon": "🧬"
    },
    "technology": {
        "id": "technology",
        "title_ar": "تكنولوجيا المعلومات",
        "title_fr": "Technologie de l'information",
        "icon": "💻"
    },
    "history": {
        "id": "history",
        "title_ar": "الدراسات التاريخية",
        "title_fr": "Études Historiques",
        "icon": "🏛️"
    },
    "geography": {
        "id": "geography",
        "title_ar": "الدراسات الجغرافية",
        "title_fr": "Études Géographiques",
        "icon": "🌍"
    },
    "palestine_geo_hist": {
        "id": "palestine_geo_hist",
        "title_ar": "جغرافية فلسطين وتاريخها",
        "title_fr": "Géographie et Histoire de la Palestine",
        "icon": "🇵🇸"
    },
    "scientific_culture": {
        "id": "scientific_culture",
        "title_ar": "الثقافة العلمية",
        "title_fr": "Culture Scientifique",
        "icon": "🔭"
    },
    "entrepreneurship": {
        "id": "entrepreneurship",
        "title_ar": "الريادة والأعمال",
        "title_fr": "Entrepreneuriat et Affaires",
        "icon": "💼"
    },
    "accounting": {
        "id": "accounting",
        "title_ar": "المحاسبة",
        "title_fr": "Comptabilité",
        "icon": "📊"
    },
    "management_economics": {
        "id": "management_economics",
        "title_ar": "الإدارة والاقتصاد",
        "title_fr": "Gestion et Économie",
        "icon": "📈"
    },
    "tilawa": {
        "id": "tilawa",
        "title_ar": "التلاوة والتجويد",
        "title_fr": "Récitation et Tajwid",
        "icon": "📿"
    },
    "vocational_industrial": {
        "id": "vocational_industrial",
        "title_ar": "المواد الصناعية والمهنية",
        "title_fr": "Sciences Industrielles & Professionnelles",
        "icon": "⚙️"
    }
}
STREAM_CATALOG = {
    "scientific": {
        "id": "scientific",
        "title_ar": "العلمي",
        "title_fr": "Scientifique",
        "icon": "🔬"
    },
    "literary": {
        "id": "literary",
        "title_ar": "الأدبي",
        "title_fr": "Littéraire",
        "icon": "📚"
    },
    "entrepreneurship": {
        "id": "entrepreneurship",
        "title_ar": "الريادة والأعمال",
        "title_fr": "Entrepreneuriat & Affaires",
        "icon": "💼"
    },
    "sharia": {
        "id": "sharia",
        "title_ar": "الشرعي",
        "title_fr": "Charia",
        "icon": "🕌"
    },
    "industrial": {
        "id": "industrial",
        "title_ar": "الصناعي",
        "title_fr": "Industriel",
        "icon": "⚙️"
    }
}


def list_levels() -> list[dict[str, str]]:
    return [{"id": k, "label": v} for k, v in LEVEL_LABELS.items() if (ROOT / k).is_dir()]


def list_streams(level: str) -> list[dict[str, Any]]:
    streams_dir = ROOT / level / "streams"
    if not streams_dir.is_dir():
        return []
    return [
        STREAM_CATALOG.get(p.name, {"id": p.name, "title_ar": p.name, "title_fr": p.name.capitalize(), "icon": "📘"})
        for p in sorted(streams_dir.iterdir())
        if p.is_dir() and not p.name.startswith("_")
    ]


def list_common_subjects(level: str) -> list[dict[str, Any]]:
    common_dir = ROOT / level / "common"
    if not common_dir.is_dir():
        return []
    return [
        {**SUBJECT_CATALOG.get(p.name, {"id": p.name, "title_ar": p.name, "title_fr": p.name}), "scope": "common"}
        for p in sorted(common_dir.iterdir())
        if p.is_dir() and not p.name.startswith("_")
    ]


def list_stream_subjects(level: str, stream: str) -> list[dict[str, Any]]:
    stream_dir = ROOT / level / "streams" / stream
    if not stream_dir.is_dir():
        return []
    return [
        {**SUBJECT_CATALOG.get(p.name, {"id": p.name, "title_ar": p.name, "title_fr": p.name}), "scope": "stream", "stream": stream}
        for p in sorted(stream_dir.iterdir())
        if p.is_dir() and not p.name.startswith("_")
    ]


def list_subjects_for_student(level: str, stream: str | None = None) -> list[dict[str, Any]]:
    items = list_common_subjects(level)
    if stream:
        items.extend(list_stream_subjects(level, stream))
    return items


def load_chapters(level: str, subject: str, stream: str | None = None) -> list[dict[str, Any]]:
    """Loads chapters from either common/ or streams/<stream>/."""
    if stream:
        chapters_dir = ROOT / level / "streams" / stream / subject / "chapters"
        pkg_prefix = f"curriculum.{level}.streams.{stream}.{subject}.chapters"
    else:
        chapters_dir = ROOT / level / "common" / subject / "chapters"
        pkg_prefix = f"curriculum.{level}.common.{subject}.chapters"

    if not chapters_dir.is_dir():
        return []

    chapters: list[dict[str, Any]] = []
    for file_path in sorted(chapters_dir.glob("ch*.py")):
        mod = importlib.import_module(f"{pkg_prefix}.{file_path.stem}")
        ch = getattr(mod, "CHAPTER", None)
        if isinstance(ch, dict):
            item = dict(ch)
            item.setdefault("level", level)
            item.setdefault("stream", stream)
            item.setdefault("subject", subject)
            item.setdefault("scope", "stream" if stream else "common")
            item.setdefault("file", str(file_path.relative_to(ROOT)))
            chapters.append(item)

    return sorted(chapters, key=lambda c: (c.get("order", 999), c.get("id", "")))
