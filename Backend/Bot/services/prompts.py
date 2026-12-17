"""Prompt templates for the internal Gemini helper (TZ §12)."""
from __future__ import annotations

CATEGORIES = [
    "family",
    "labor",
    "criminal",
    "civil",
    "business",
    "tax",
    "administrative",
    "inheritance",
    "real_estate",
    "other",
]

ANALYSIS_PROMPT = """Sen advokatlik byurosi uchun ichki yordamchisan. Quyidagi mijoz murojaatini tahlil qil.
Faqat advokatlar uchun ishlaysan — mijozga hech qachon to'g'ridan-to'g'ri yuridik javob bermaysan.

Mijoz murojaati:
\"\"\"
{text}
\"\"\"

Quyidagi JSON formatda javob ber (boshqa hech narsa qo'shma):
{{
  "summary": "Murojaatning 3-5 jumlali qisqacha mazmuni (o'zbek tilida)",
  "category": "quyidagilardan biri: {categories}",
  "topic_name": "Topic uchun 2-4 so'zli qisqa nom",
  "draft": "Advokat uchun draft javob (o'zbek tilida, 3-6 jumla)",
  "is_spam": true yoki false (reklama/spam/noo'rin bo'lsa true)
}}"""
