"""
Extração de dados revisada — 159 artigos incluídos na Fase 2.
Inclui sobreposições manuais para todos os casos ambíguos identificados na revisão.
Saída: extraction_data.csv
"""

import csv
import re
from collections import Counter

# ── Sobreposições manuais de abordagem ────────────────────────────────────────
# Formato: ID → (Primary_Approach, Secondary_Approach)
MANUAL_APPROACH = {
    # LLM falsos positivos (transformer ≠ language model)
    "A150": ("Deep Learning", "CNN"),             # spatial transformer network, not LLM
    "A191": ("Deep Learning", "Transformer"),      # cascade transformer, not language model
    "A209": ("Deep Learning", "Transformer"),      # cascade relationship transformer
    "A194": ("GNN", "Graph embedding"),            # graph-level embedding for cascades

    # LLM falsos negativos
    "A079": ("LLM/Pre-trained", "Multimodal"),     # keywords: "large language models"
    "A082": ("LLM/Pre-trained", ""),               # keywords: "llms; popularity prediction"
    "A187": ("LLM/Pre-trained", "Zero-shot"),      # zero-shot evaluation with LLMs

    # Hawkes falso negativo
    "A026": ("Hawkes/Point Process", "Deep Learning"),  # RMTPP = recurrent marked TPP

    # Not specified → Feature-based ML
    "A003": ("Feature-based ML", ""),
    "A005": ("Feature-based ML", "Statistical"),
    "A016": ("Feature-based ML", ""),
    "A035": ("Feature-based ML", ""),
    "A042": ("Feature-based ML", ""),
    "A046": ("Feature-based ML", ""),
    "A048": ("Feature-based ML", ""),
    "A067": ("Feature-based ML", "Time Series"),
    "A070": ("Feature-based ML", ""),
    "A072": ("Feature-based ML", ""),
    "A108": ("Feature-based ML", ""),
    "A120": ("Feature-based ML", "Deep Learning"),
    "A129": ("Feature-based ML", ""),
    "A172": ("Feature-based ML", ""),
    "A173": ("Feature-based ML", ""),
    "A174": ("Feature-based ML", ""),
    "A175": ("Feature-based ML", ""),
    "A200": ("Mathematical/Statistical", ""),
    "A212": ("Feature-based ML", ""),
    "A227": ("Feature-based ML", ""),
    "A233": ("Feature-based ML", "Spatiotemporal"),
    "A234": ("Feature-based ML", "Tree-based"),
    "A236": ("Feature-based ML", ""),
    "A265": ("Feature-based ML", ""),
    "A281": ("Feature-based ML", ""),

    # Not specified → Mathematical/Statistical
    "A031": ("Mathematical/Statistical", ""),   # (excluído, mas mantido por segurança)
    "A055": ("Mathematical/Statistical", ""),
    "A125": ("Mathematical/Statistical", ""),
    "A185": ("Mathematical/Statistical", ""),
    "A220": ("Mathematical/Statistical", ""),
    "A249": ("Mathematical/Statistical", ""),
    "A264": ("Mathematical/Statistical", ""),

    # Not specified → Deep Learning
    "A019": ("Deep Learning", ""),
    "A264": ("Deep Learning", "Survival analysis"),

    # Not specified → Diffusion Model
    "A086": ("Diffusion Model", "Mathematical/Statistical"),
    "A146": ("Diffusion Model", ""),
    "A239": ("Diffusion Model", ""),

    # Not specified → Mathematical/Statistical (remaining)
    "A004": ("Mathematical/Statistical", "Dynamic process model"),
    "A124": ("Mathematical/Statistical", ""),

    # Not specified → Feature-based ML (remaining)
    "A204": ("Feature-based ML", ""),
    "A244": ("Feature-based ML", "Network analysis"),

    # Feature-based ML corrections
    "A089": ("Feature-based ML", "Graph analysis"),  # feature selection, graph is domain
    "A121": ("Feature-based ML", "LLM/Pre-trained"),  # BERTopic + ML comparison
    "A128": ("Diffusion Model", "Feature-based ML"),   # cascading diffusion + features
}

# ── Sobreposições manuais de plataforma ───────────────────────────────────────
MANUAL_PLATFORM = {
    "A033": "Twitter/X",   # paper on Twitter cascade clearly
    "A108": "Facebook",    # Evons dataset: Facebook engagement counts
    "A113": "Twitter/X; Facebook",  # empirical social network datasets
    "A128": "Weibo",       # micro-blog (Weibo)
    "A185": "Weibo",       # keywords: Weibo
    "A204": "Twitter/X; Facebook; Reddit",
    "A227": "Twitter/X",   # "micro-blogging social network (Twitter)"
    "A233": "Flickr",      # photo cascade on Flickr
}

# ── Padrões de plataforma ─────────────────────────────────────────────────────
PLATFORMS = {
    "Twitter/X":     r"\btwitter\b|\btweet\b|\bretweet\b|\bx\.com\b",
    "Weibo":         r"\bweibo\b|\bsina weibo\b|\bweibo\.com\b",
    "YouTube":       r"\byoutube\b",
    "Facebook":      r"\bfacebook\b|\bfb\b(?!\w)",
    "Reddit":        r"\breddit\b|\bsubreddit\b",
    "Instagram":     r"\binstagram\b",
    "TikTok":        r"\btiktok\b|\btik tok\b",
    "WeChat":        r"\bwechat\b",
    "Digg":          r"\bdigg\b",
    "Flickr":        r"\bflickr\b",
    "LinkedIn":      r"\blinkedin\b",
    "BBS/Forum":     r"\bbbs\b|\bbulletin board\b",
    "News platform": r"\btencent news\b",
    "MemeTracker":   r"\bmemetracker\b",
    "Stack Exchange": r"\bstack exchange\b",
}

# ── Padrões de abordagem ───────────────────────────────────────────────────────
APPROACHES = {
    "GNN": (
        r"\bgraph (neural|convolutional|attention)\b"
        r"|\bgcn\b|\bgat\b|\bgraphsage\b"
        r"|\bgraph neural network\b|\bgraph-based\b"
        r"|\bgraph transformer\b"
        r"|\bhypergraph\b"
    ),
    "Hawkes/Point Process": (
        r"\bhawkes\b|\btemporal point process\b|\bpoint process\b"
        r"|\bself-exciting\b|\brmtpp\b|\bntpp\b"
    ),
    "LLM/Pre-trained": (
        r"\bbert\b|\broberta\b|\bgpt[-\s]?\d\b|\blarge language model\b"
        r"|\bllm\b(?!\w)|\bzero-shot\b|\bfew-shot\b|\bpre-trained\b"
        r"|\bindobert\b|\bindobertweet\b"
    ),
    "Deep Learning": (
        r"\blstm\b|\bgru\b|\brnn\b|\brecurrent neural\b"
        r"|\bcnn\b|\bconvolutional neural\b"
        r"|\bdeep (learning|neural|model)\b"
        r"|\battention mechanism\b|\bneural network\b"
        r"|\bseq2seq\b|\bvariational autoencoder\b|\bvae\b"
        r"|\bmultihead\b|\btransformer\b"
    ),
    "Feature-based ML": (
        r"\brandom forest\b|\bsvm\b|\bsupport vector\b"
        r"|\blogistic regression\b|\bxgboost\b|\bgradient boost\b"
        r"|\bfeature (engineering|selection|extraction)\b"
        r"|\bmachine learning\b(?!.*deep)"
        r"|\bdecision tree\b|\bnaive bayes\b"
    ),
    "Diffusion Model": (
        r"\bsir\b(?!\w)|\bseir\b|\bindependent cascade\b"
        r"|\blinear threshold\b|\bepidemi\w+ model\b"
        r"|\bcontagion model\b"
    ),
    "Time Series": (
        r"\btime.series\b|\bautoregressive\b|\barima\b"
        r"|\btemporal forecasting\b"
    ),
    "Mathematical/Statistical": (
        r"\bprobabilistic model\b|\bmathematical model\b"
        r"|\bstochastic\b(?!.*neural)|\bpower law\b"
        r"|\bstatistical model\b|\bsurvival (process|model|analysis)\b"
        r"|\bsimulation\b(?!.*neural)"
    ),
    "Reinforcement Learning": (
        r"\breinforcement learning\b|\bq-learning\b|\bpolicy gradient\b"
    ),
}

# ── Padrões de tarefa ─────────────────────────────────────────────────────────
TASKS = {
    "Cascade size regression":  r"\bcascade size\b|\bfinal size\b|\bnumber of (retweets|reposts|shares)\b",
    "Popularity regression":    r"\bpopularity (prediction|forecasting)\b|\bpredicting popularity\b",
    "Virality classification":  r"\bviral(ity)? (prediction|classification)\b|\bclassif\w+ viral\b|\bgo viral\b",
    "Timing prediction":        r"\btiming\b.{0,30}\bviral\b|\bwhen\b.{0,20}\bviral\b|\bpeak time\b|\bburst time\b",
    "Engagement prediction":    r"\bview (count|prediction)\b|\blikes?\b.{0,15}\bpredict\b|\bcomments?\b.{0,15}\bpredict\b",
    "Outbreak/Growth prediction": r"\boutbreak\b|\bgrowth (prediction|forecasting)\b|\bburst prediction\b",
}

# ── Padrões de janela de observação precoce ───────────────────────────────────
EARLY_PATTERNS = [
    (r"pre.?publication|before publication", "Pre-publication"),
    (r"zero.shot|without.*observation|without.*cascade data", "Zero observation"),
    (r"first (\d+)\s*hour", r"First \1h"),
    (r"within (\d+)\s*hour", r"Within \1h"),
    (r"(\d+)\s*hour.{0,10}window", r"\1h window"),
    (r"(\d+)\s*minutes?\s*(window|observation)", r"\1 min window"),
    (r"first (\d+)\s*day", r"First \1 days"),
    (r"(\d+)%\s*(of the cascade|observation|of cascade)", r"\1% cascade"),
    (r"early.stage", "Early-stage"),
    (r"initial (observation|cascade|seed)", "Initial observation"),
    (r"early (observation|prediction|stage)", "Early observation"),
    (r"first (\d+)\s*(retweet|repost|share|interaction)", r"First \1 interactions"),
]

# ── Padrões de métricas ───────────────────────────────────────────────────────
EVAL_METRICS = {
    "MSLE":    r"\bmsle\b|\bmean squared log.?error\b",
    "MAE":     r"\bmae\b|\bmean absolute error\b",
    "RMSE":    r"\brmse\b|\broot mean squared\b",
    "MAPE":    r"\bmape\b|\bmean absolute percentage\b",
    "MSE":     r"\bmse\b|\bmean squared error\b",
    "Accuracy": r"\baccuracy\b",
    "F1":      r"\bf1.score\b|\bf[-\s]measure\b",
    "AUC/ROC": r"\bauc\b|\broc\b|\barea under.*curve\b",
    "Precision/Recall": r"\bprecision\b|\brecall\b",
    "NDCG":    r"\bndcg\b|\bnormalized discounted\b",
    "Pearson/Spearman": r"\bpearson\b|\bspearman\b",
}


def extract_platforms(text, manual=None):
    if manual:
        return manual
    found = []
    text_lower = text.lower()
    for label, pattern in PLATFORMS.items():
        if re.search(pattern, text_lower, re.IGNORECASE):
            found.append(label)
    if not found:
        if re.search(r"\bonline social network\b|\bsocial media\b|\bsocial network\b", text_lower):
            found = ["OSN (general)"]
        else:
            found = ["Not specified"]
    return "; ".join(found)


def extract_approach(text, id_):
    if id_ in MANUAL_APPROACH:
        p, s = MANUAL_APPROACH[id_]
        return p, s
    text_lower = text.lower()
    found = []
    for label, pattern in APPROACHES.items():
        if re.search(pattern, text_lower, re.IGNORECASE):
            found.append(label)
    if not found:
        return "Not specified", ""
    # Priority: GNN > Hawkes > LLM > DL > Feature-based ML > others
    priority = ["GNN", "Hawkes/Point Process", "LLM/Pre-trained", "Deep Learning",
                "Feature-based ML", "Diffusion Model", "Time Series",
                "Mathematical/Statistical", "Reinforcement Learning"]
    primary = next((p for p in priority if p in found), found[0])
    secondary = "; ".join([f for f in found if f != primary])
    return primary, secondary


def extract_task(text):
    found = []
    text_lower = text.lower()
    for label, pattern in TASKS.items():
        if re.search(pattern, text_lower, re.IGNORECASE):
            found.append(label)
    return "; ".join(found) if found else "Popularity/virality prediction"


def extract_early_window(text):
    for pattern, label in EARLY_PATTERNS:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            if r'\1' in label and m.lastindex and m.lastindex >= 1:
                label = label.replace(r'\1', m.group(1))
            return label
    return "Not specified"


def extract_metrics(text):
    found = []
    text_lower = text.lower()
    for label, pattern in EVAL_METRICS.items():
        if re.search(pattern, text_lower, re.IGNORECASE):
            found.append(label)
    return "; ".join(found) if found else "Not specified"


# ── Main ───────────────────────────────────────────────────────────────────────
CSV_IN = "screening_phase1.csv"
CSV_OUT = "extraction_data.csv"

with open(CSV_IN, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

included = [r for r in rows if r.get("Phase2_Decision") == "Include"]

extracted = []
for r in included:
    id_ = r["ID"]
    text = f"{r['Title']} {r['Abstract']} {r['Keywords']}"

    platform = extract_platforms(text, MANUAL_PLATFORM.get(id_))
    primary_approach, secondary_approach = extract_approach(text, id_)
    task = extract_task(text)
    early_window = extract_early_window(text)
    metrics = extract_metrics(text)

    extracted.append({
        "ID": id_,
        "Year": r["Year"],
        "Venue": r["Venue"][:80],
        "Title": r["Title"],
        "DOI": r["DOI"],
        "Platform": platform,
        "Primary_Approach": primary_approach,
        "Secondary_Approach": secondary_approach,
        "Task": task,
        "Early_Window": early_window,
        "Eval_Metrics": metrics,
        "Phase2_Reason": r.get("Phase2_Reason", ""),
    })

OUT_FIELDS = ["ID", "Year", "Venue", "Title", "DOI",
              "Platform", "Primary_Approach", "Secondary_Approach",
              "Task", "Early_Window", "Eval_Metrics", "Phase2_Reason"]

with open(CSV_OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=OUT_FIELDS)
    w.writeheader()
    w.writerows(extracted)

print(f"Artigos extraídos: {len(extracted)}\n")

print("=== PLATAFORMA ===")
plat_counter = Counter()
for e in extracted:
    for p in e["Platform"].split("; "):
        plat_counter[p.strip()] += 1
for k, v in plat_counter.most_common(15):
    print(f"  {k}: {v}")

print("\n=== ABORDAGEM PRIMÁRIA ===")
approach_counter = Counter(e["Primary_Approach"] for e in extracted)
for k, v in approach_counter.most_common():
    print(f"  {k}: {v}")

print("\n=== TAREFA ===")
task_counter = Counter()
for e in extracted:
    for t in e["Task"].split("; "):
        task_counter[t.strip()] += 1
for k, v in task_counter.most_common(10):
    print(f"  {k}: {v}")

print("\n=== JANELA PRECOCE ===")
window_counter = Counter(e["Early_Window"] for e in extracted)
for k, v in window_counter.most_common(12):
    print(f"  {k}: {v}")

print("\n=== MÉTRICAS ===")
metric_counter = Counter()
for e in extracted:
    for m in e["Eval_Metrics"].split("; "):
        metric_counter[m.strip()] += 1
for k, v in metric_counter.most_common(12):
    print(f"  {k}: {v}")

print("\n=== ANO ===")
year_counter = Counter(e["Year"] for e in extracted)
for k, v in sorted(year_counter.items()):
    bar = "█" * v
    print(f"  {k}: {bar} ({v})")

# Remaining "Not specified" approaches
remaining_ns = [e for e in extracted if e["Primary_Approach"] == "Not specified"]
if remaining_ns:
    print(f"\n=== ABORDAGEM AINDA SEM CLASSIFICAÇÃO ({len(remaining_ns)}) ===")
    for e in remaining_ns:
        print(f"  {e['ID']} | {e['Title'][:60]}")
