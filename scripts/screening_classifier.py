"""
Triagem Fase 1 — Reviewer 1 (IA)
Revisão Sistemática: Early Prediction of Virality in Social Media Platforms

Critérios de inclusão:
  I1 — propõe ou avalia modelos de predição de viralidade em redes sociais
  I2 — predição antecipada (early prediction)
  I3 — plataformas de redes sociais
  I4 — estudo empírico com avaliação quantitativa
  I5 — publicado em periódico ou conferência com revisão por pares
  I6 — publicado entre 2015 e 2025

Critérios de exclusão:
  E1 — apenas análise retrospectiva, sem predição
  E2 — foco principal em fake news, desinformação ou spam
  E3 — contexto epidemiológico/biológico
  E4 — plataformas não relacionadas a redes sociais
  E5 — short paper (<4 páginas)
  E8 — sem método reprodutível
"""

import csv
import re
from collections import Counter


# ─── Utilitários ──────────────────────────────────────────────────────────────

def _has_any(text: str, patterns: list[str]) -> bool:
    """Check if any plain string or regex pattern matches text."""
    for p in patterns:
        if '\\' in p or '[' in p or '(' in p:
            if re.search(p, text):
                return True
        else:
            if p in text:
                return True
    return False


# ─── Sinais de plataforma social (I3) ─────────────────────────────────────────

PLATFORM_SIGS = [
    "twitter", "facebook", "instagram", "tiktok", "youtube", "reddit",
    "weibo", "social media", "social network", "microblog", "digg",
    "tumblr", "sina ", "douyin", "vine", "flickr", "snapchat",
    "online social", "social platform", "social networking",
    "news feed", "online community", "user-generated", "ugc",
    "media platform", "online platform"
]

# ─── Padrões de predição de viralidade/popularidade (I1) ──────────────────────

VIRALITY_PRED_PATS = [
    # padrões adjacentes
    r"predict\w* virali", r"virali\w* predict", r"forecast\w* virali",
    r"predict\w* popular", r"popular\w* predict", r"forecast\w* popular",
    r"predict\w* cascade", r"cascade\w* predict", r"forecast\w* cascade",
    r"predict\w* spread\b", r"spread\w* predict",
    r"predict\w* diffusion", r"diffusion\w* predict",
    r"predict\w* retweet", r"retweet\w* predict",
    r"predict\w* resharing", r"predict\w* forwarding",
    r"predict\w* viral\b", r"viral\w* predict",
    r"predict\w* engagement",
    r"predict\w* propagat", r"propagat\w* predict",
    r"predict\w* (?:like|view|share|traffic|click)\b",
    r"virality timing", r"viral timing",
    r"information.*cascade.*(?:predict|forecast)",
    r"(?:predict|forecast).*information.*cascade",
    r"cascade.*growth.*(?:predict|forecast)",
    r"(?:predict|forecast).*cascade.*growth",
    r"forecast\w* (?:diffusion|propagation|spread)",
    r"(?:diffusion|propagation|spread).*forecast",
    # padrões com gap (ex: "predicting Twitter hashtags popularity")
    r"predict\w*.{1,40}popular", r"predict\w*.{1,40}viral\b",
    r"forecast\w*.{1,40}popular", r"forecast\w*.{1,40}viral\b",
    # viral message / viral content influence
    r"influence of viral message", r"viral message.*predict",
    r"viral content.*predict", r"predict.*viral content",
    r"virality of (?:fake|content|post|video|tweet)",
]

# ─── Sinais de antecipação (I2) ───────────────────────────────────────────────

EARLY_SIGS = [
    "early predict", "early-stage", "early stage", "early observation",
    "early phase", "first hour", "first day", "initial hour",
    "initial stage", "initial phase", "few hours", "within hours",
    "at posting time", "at upload time", "pre-viral",
    "virality timing", "time to viral", "time-to-viral",
    "cold start", "limited observation", "early cascade",
    "beginning of the cascade", "initial observations",
    "early prediction", "predict early", "nascent", "incipient",
    "immediately after post", "shortly after post",
    "at the time of posting", "early detection of viral",
    "early adoption",
]
EARLY_RE_PATS = [
    r"within \d+ hour", r"within \d+ minute", r"first \d+ hour",
    r"given.*early.*cascade", r"given.*few.*retweet",
    r"predict\w* before.*viral", r"before.*go\w* viral",
]

# ─── Sinais de avaliação quantitativa (I4) ────────────────────────────────────

EVAL_SIGS = [
    "experiment", "dataset", "accuracy", "f1 ", "f1-", "auc ", "precision",
    "recall", "baseline", "evaluation", "performance", "benchmark", "rmse",
    "mae ", "classification", "regression", "train", "test set",
    "cross-valid", "ground truth", "real-world data", "empirical",
    "comparison with", "outperform", "results show", "we evaluate",
    "we assess", "we compare",
    # sinais implícitos de método empírico
    "machine learning", "deep learning", "neural network", "neural",
    "we propose", "we show that", "we demonstrate", "we present",
    "our results", "our model", "our approach", "proposed model",
    "proposed method", "our method", "results suggest", "results indicate",
]


# ─── Classificador principal ──────────────────────────────────────────────────

def classify(title: str, abstract: str, keywords: str, year: str, venue: str):
    """Return (decision, reason) for one article."""
    t = (title or "").lower()
    ab = (abstract or "").lower()
    kw = (keywords or "").lower()
    all_text = t + " " + ab + " " + kw
    year_int = int(year) if str(year).isdigit() else 0

    # ── I6: fora do período ─────────────────────────────────────────────────
    if year_int and (year_int < 2015 or year_int > 2025):
        return "Exclude", f"I6 — ano {year_int} fora do intervalo 2015-2025"

    # ── E3: contexto epidemiológico/biológico ───────────────────────────────
    e3_hard = [
        "disease transmission", "infection rate", r"r0 predict",
        "pathogen", "herd immunity",
        "epidemiological model", r"\bseir\b", r"\bsird\b", r"\bsir model\b",
        "pandemic simulation", "public health surveillance",
        "mortality predict", "hospitalization predict",
        "clinical outcome", "patient outcome", "number of cases",
        "case count", "dengue", "norovirus", "brucellosis", "rift valley",
        "influenza outbreak", "disease outbreak",
        "infectious viral diseases", "infectious disease",
        "digital epidemiology", "infodemiology",
    ]
    for sig in e3_hard:
        if _has_any(all_text, [sig]):
            content_ctx = _has_any(all_text, [
                "viral content", "viral post", "viral video", "viral tweet",
                "content virality", "virality of content", "cascade size",
                "information diffusion prediction", "cascade prediction"])
            if not content_ctx:
                return "Exclude", f"E3 — contexto epidemiológico ('{sig}')"

    # COVID/epidemic in title without content virality focus
    if re.search(r'\b(covid|coronavirus|pandemic|epidemic|infodemic)\b', t):
        content_focus = _has_any(t, [
            "viral content", "viral post", "virality", "cascade", "diffusion"])
        if not content_focus:
            return "Exclude", "E3 — predição de doença/pandemia, não de conteúdo viral"

    # Viral outbreaks (disease sense)
    if re.search(r'(?:detect|monitor|track|forecast)\w*\s+(?:viral\s+)?outbreaks?', all_text):
        content_ctx = _has_any(all_text, ["cascade prediction", "content virality", "viral post"])
        if not content_ctx:
            return "Exclude", "E3 — previsão/detecção de surtos epidêmicos, não de conteúdo viral"

    # ── E2: fake news / desinformação como TAREFA PRINCIPAL ────────────────
    e2_task = [
        "fake news detection", "misinformation detection", "disinformation detection",
        "detecting fake news", "detecting misinformation", "identifying fake news",
        "identify misinformation", "rumor detection", "rumour detection",
        "fact-check", "fact check", "debunking", "hoax detection",
        "credibility detection", "claim verification", "veracity",
        "false news detection",
    ]
    for sig in e2_task:
        if sig in all_text:
            virality_focus = re.search(
                r"predict\w* virali|virali\w* predict|early predict.*fake|"
                r"predicting.*virality|virality prediction|virality of fake",
                all_text)
            if virality_focus:
                return "Uncertain", (
                    "prediz viralidade de fake news — borderline E2/I1, "
                    "verificar se foco principal é predição de viralidade ou detecção de fake news")
            return "Exclude", f"E2 — tarefa principal é {sig}"

    e2_central = [
        "conspiracy theor", "hate speech", "abusive content",
        "clickbait detection", "satirical news",
    ]
    for sig in e2_central:
        if sig in all_text and "virality" not in all_text:
            return "Exclude", f"E2 — foco em {sig}"

    # ── E4: plataforma de estudo não é rede social ──────────────────────────
    e4_pats = [
        r"\bemail (?:campaign|marketing|network|diffusion)\b",
        r"\bblockchain (?:network|diffusion|spread)\b",
        r"vehicular (?:network|ad hoc)",
        r"wireless sensor network",
        r"peer-to-peer (?:network|file)",
        r"corporate (?:network|email)",
        r"social contact network.*(?:disease|outbreak|epidemic)",
    ]
    for pat in e4_pats:
        if re.search(pat, all_text):
            return "Exclude", "E4 — plataforma de estudo não é rede social"

    # ── Influence maximization como TAREFA PRINCIPAL ────────────────────────
    if (re.search(r'\binfluence maximiz', t) or re.search(r'\binfluence maximis', t)
            or re.search(r'\bmaximiz\w* (?:influence|impact)\b', t)):
        return "Exclude", "tarefa principal é maximização de influência, não predição de viralidade"
    if (re.search(r'\binfluence maximiz', ab[:250]) and not _has_any(t, [
            "viral", "virality", "predict", "popular", "cascade"])):
        return "Exclude", "foco em maximização de influência, não predição de viralidade"

    # ── Sinais de inclusão ──────────────────────────────────────────────────
    has_platform = _has_any(all_text, PLATFORM_SIGS)
    has_virality_pred = _has_any(all_text, VIRALITY_PRED_PATS)
    has_early = (_has_any(all_text, EARLY_SIGS) or
                 _has_any(all_text, EARLY_RE_PATS))
    has_eval = _has_any(all_text, EVAL_SIGS)

    # ── Decisão ─────────────────────────────────────────────────────────────

    # Include forte: I1 + I2 + I3 + I4
    if has_virality_pred and has_platform and has_eval and has_early:
        return "Include", (
            "predição antecipada de viralidade/popularidade "
            "em plataforma social, com avaliação quantitativa")

    if has_virality_pred and has_platform and has_eval:
        return "Uncertain", (
            "predição de viralidade/popularidade em rede social com avaliação, "
            "mas não claro se é antecipada (I2) — verificar texto completo")

    if has_virality_pred and has_early and has_eval:
        return "Include", (
            "predição antecipada de viralidade/popularidade com avaliação "
            "(confirmar plataforma no texto completo)")

    if has_virality_pred and has_platform:
        return "Uncertain", (
            "predição de viralidade em rede social, avaliação quantitativa "
            "e/ou caráter antecipado não confirmados — verificar")

    # Predição de viralidade + early sem plataforma/avaliação explícita → Uncertain
    if has_virality_pred and has_early:
        return "Uncertain", (
            "abstract indica predição antecipada de viralidade, "
            "mas plataforma social e/ou avaliação quantitativa não confirmadas — verificar")

    # Predição de viralidade detectada sem plataforma explícita → Uncertain (verificar texto)
    if has_virality_pred and has_eval:
        return "Uncertain", (
            "predição de viralidade/popularidade com avaliação quantitativa, "
            "mas plataforma social e caráter antecipado não confirmados no abstract — verificar")

    if has_virality_pred:
        return "Uncertain", (
            "prediz viralidade/popularidade, mas plataforma social, "
            "avaliação e caráter antecipado não confirmados no abstract — verificar")

    # Cascade prediction
    cascade_sigs = [
        r"cascade size", r"cascade growth", r"information cascade",
        r"cascade dynamic", r"cascade depth", r"cascade breadth",
        r"cascade evolution", r"cascade outbreak",
    ]
    has_cascade = _has_any(all_text, cascade_sigs)
    if has_cascade and has_eval:
        return "Uncertain", (
            "predição de cascata de informação, caráter antecipado (I2) "
            "não claro no abstract — verificar texto completo")

    # Diffusion/propagation prediction with social platform
    diff_pats = [
        r"information diffusion", r"information propagation",
        r"(?:predict|forecast).*spread", r"spread.*(?:predict|forecast)",
        r"(?:predict|forecast).*propagat",
    ]
    has_diff = _has_any(all_text, diff_pats)
    if has_diff and has_platform and has_eval:
        return "Uncertain", (
            "predição de difusão/propagação em rede social, foco em "
            "viralidade de conteúdo e caráter antecipado não confirmados — verificar")

    # Virality/popularity keyword + social platform → verificar (sem exigir eval explícita)
    if has_platform:
        pop_sigs = [
            "virality", "viral content", "viral post", "viral video",
            "trending", "engagement", "retweet", "reshare", "diffusion",
            "cascade", "viral message",
        ]
        if _has_any(all_text, pop_sigs):
            return "Uncertain", (
                "menciona viralidade/popularidade em rede social — "
                "presença de modelo preditivo e caráter antecipado não claros, verificar")

    # Social influence prediction in social network
    if re.search(r"social influence predict", all_text) and has_platform:
        return "Uncertain", (
            "predição de influência social em rede social, "
            "verificar se equivale a predição de viralidade de conteúdo")

    return "Exclude", "abstract não indica predição de viralidade em plataforma de rede social"


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    in_path = "/home/tiago/revisaoSistematica/screening_phase1.csv"

    with open(in_path, newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))

    for row in rows:
        d, r = classify(
            row['Title'], row['Abstract'], row['Keywords'],
            row['Year'], row['Venue']
        )
        row['Reviewer1_Decision'] = d
        row['Reviewer1_Reason'] = r

    counts = Counter(r['Reviewer1_Decision'] for r in rows)
    print(f"Include: {counts['Include']}  |  "
          f"Uncertain: {counts['Uncertain']}  |  "
          f"Exclude: {counts['Exclude']}")
    print(f"Total: {sum(counts.values())}")

    fieldnames = list(rows[0].keys())
    with open(in_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print("Arquivo salvo.")

    print("\nCategorias de exclusão:")
    exc_cats = Counter()
    for r in rows:
        if r['Reviewer1_Decision'] == 'Exclude':
            exc_cats[r['Reviewer1_Reason'][:60]] += 1
    for cat, cnt in exc_cats.most_common():
        print(f"  [{cnt:3d}] {cat}")

    return rows


if __name__ == "__main__":
    main()
