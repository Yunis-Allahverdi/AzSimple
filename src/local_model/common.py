"""Hissə 5 üçün ortaq funksiyalar: oxunaqlılıq göstəriciləri və səviyyə adları."""
import re

SEVIYYELER = {"usaq": "uşaq", "yeniyetme": "yeniyetmə", "umumi": "ümumi"}
SAITLER = set("aıoueəiöüAIOUEƏİÖÜ")


def olc(metn):
    """Orta cümlə uzunluğu (söz), sözdə orta heca (= sait sayı), uzun söz faizi (>=4 heca)."""
    metn = re.sub(r"^\d+(\.\d+)*\.\s*", "", metn)  # əvvəldəki "1." / "5.1." nömrəsini at
    cumleler = [c for c in re.split(r"[.!?]+", metn) if c.strip()]
    sozler = re.findall(r"\w+", metn)
    hecalar = [sum(h in SAITLER for h in s) for s in sozler]
    return {
        "cumle_uzunlugu": round(len(sozler) / max(len(cumleler), 1), 1),
        "heca_soz": round(sum(hecalar) / max(len(sozler), 1), 2),
        "uzun_soz_faiz": round(100 * sum(h >= 4 for h in hecalar) / max(len(sozler), 1), 1),
    }


def qisa_prompt(metn, seviyye):
    """Öyrətmə və demo üçün qısa təlimat (Hissə 2 ilə razılaşdırılacaq)."""
    return f"Mətni {seviyye} səviyyəsi üçün sadələşdir:\n{metn}"
