# SPDX-License-Identifier: CC-BY-SA-4.0
"""NAVIC Offline Deterministic Master Tailor + Optional External/Local LLM Adapter.

Core Open-Source Principle:
  - Essential Master Tailor Q&A, fit diagnostics, fabric advice, seam guidance, and
    pattern-context explanations ALWAYS work 100% free & offline with ZERO API keys.
  - Users can optionally connect a locally hosted model (e.g. Ollama running Llama/Qwen/Mistral)
    or an OpenAI-compatible endpoint. Every external prompt is strictly grounded with
    NAVIC's verified deterministic measurements, pieces, and fabric layout so the LLM
    cannot hallucinate altered dimensions.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Literal

ProviderKind = Literal["offline", "ollama", "openai_compatible"]


@dataclass(frozen=True)
class AIProviderConfig:
    provider: ProviderKind = "offline"
    base_url: str | None = None
    model_name: str | None = None
    api_key: str | None = None
    timeout_seconds: float = 18.0


@dataclass(frozen=True)
class _KnowledgeTopic:
    topic_id: str
    title: str
    keywords: tuple[str, ...]
    answer: str
    quick_actions: tuple[str, ...]
    related_lesson: int | None = None


_MASTER_TAILOR_TOPICS: tuple[_KnowledgeTopic, ...] = (
    _KnowledgeTopic(
        topic_id="shoulder_slip",
        title="Fixing Slipping Shoulders (Especially on Deep-Back Kurtis & Blouses)",
        keywords=("shoulder", "slip", "slipping", "falling", "strap", "teera", "deep back"),
        answer=(
            "Shoulders slip off when the neckline opening is too wide for a deep back cut (more than 5 inches deep). "
            "Master Tailor 3-step fix:\n"
            "1. **Pattern Fix:** Reduce half-shoulder width by 6–12 mm (1/4–1/2 in) when Back Neck Depth exceeds 5 in (NAVIC applies this deep-back shoulder adjustment automatically!).\n"
            "2. **Shoulder Seam Tilt:** Stitch the shoulder seam slightly deeper (3 mm downward) toward the NECKLINE end rather than the armhole end — this pulls the neck edge gently inward.\n"
            "3. **Back Dori / Tie:** If your back neckline is deeper than 8 inches, attach a matching fabric dori/tie 2.5 inches below the shoulder seam."
        ),
        quick_actions=("Check Back Neck Depth in Studio", "Tilt shoulder seam 3 mm inward at neck", "Review Lesson 11 & Lesson 13"),
        related_lesson=13,
    ),
    _KnowledgeTopic(
        topic_id="armhole_pull",
        title="Fixing Tight Armholes, Underarm Bunching or Sleeve Puckers",
        keywords=("armhole", "arm", "sleeve", "pucker", "tight underarm", "muddha", "baju", "bicep", "cap"),
        answer=(
            "Armhole & sleeve issues come from three classic causes:\n"
            "1. **Front Armhole Bunching:** Ensure the Front armhole is scooped 12–19 mm (1/2–3/4 in) deeper inward than the Back armhole.\n"
            "2. **Sleeve Cap Puckers:** A matched sleeve cap is ~22 mm longer than the armhole to create invisible 3D ease over the shoulder bone. Run two basting threads over the top cap, draw gently until it cups smoothly with zero pleats, and stitch with the SLEEVE facing UP.\n"
            "3. **Armhole Too Tight:** Check that bicep ease is at least 1.5 in (38 mm) for woven cotton and verify Front (1 notch) matches Front armhole."
        ),
        quick_actions=("Verify 1 notch = Front, 2 notches = Back", "Run 2 easing rows on sleeve cap", "Review Lesson 9 (Sleeve Setting)"),
        related_lesson=9,
    ),
    _KnowledgeTopic(
        topic_id="blouse_fit",
        title="Blouse Bust Fit, Apex Placement, Gaping Neckline & Hook Placket",
        keywords=("blouse", "bust", "dart", "apex", "princess", "gape", "gaping", "hook", "placket", "saree"),
        answer=(
            "For a crisp, boutique-fitted Indian Saree or Princess-Cut Blouse:\n"
            "1. **Bust Apex & Darts:** Every dart must point toward the bust apex but STOP 20–25 mm (about 1 inch) before the apex — taper off the fold and hand-tie thread tails (never backstitch dart tips!).\n"
            "2. **Front Neck Gaping:** Measure BOTH Upper Bust and Full Bust separately. For fuller busts, upper-chest width comes from Upper Bust so the neckline hugs flat.\n"
            "3. **45° Bias Neck Strip:** Always cut neckline finishing strips (ureb patti) strictly at 45° diagonal bias and clip inner curves every 1 cm.\n"
            "4. **Alteration Safety:** Keep 1.5-inch side seam margins with 2 extra parallel stitch rows inside."
        ),
        quick_actions=("Draft 4-Dart or Princess-Cut Blouse in Studio", "Stop darts 1 in short of apex", "Review Lesson 13"),
        related_lesson=13,
    ),
    _KnowledgeTopic(
        topic_id="crotch_trouser_fit",
        title="Salwar, Palazzo, Cigarette Pant & Churidar Crotch / Leg Fit",
        keywords=("crotch", "aasan", "salwar", "patiala", "palazzo", "pant", "cigarette", "trouser", "churidar", "twist", "pleat"),
        answer=(
            "Bottoms fit cleanly when crotch geometry and grainline stay true:\n"
            "1. **Crotch Tight / Digging In:** Never measure Crotch Depth (Aasan) on a soft sofa — sit on a hard flat chair. Always double-stitch the curved crotch U-seam for strength.\n"
            "2. **Back Waist Slipping Down (Palazzo / Pants):** The Back panel MUST sit ~1.25 inches taller at Center Back than Front (NAVIC drafts this lift automatically).\n"
            "3. **Trouser Leg Twisting:** Measure from the vertical center-crease grainline to the selvedge at BOTH waist and hem — even a 1 cm grain tilt makes legs twist.\n"
            "4. **Churidar Knee Fit:** Cut Churidar legs strictly on a 45° true bias fold (keep Waist Belt on straight grain) and leave a 4-inch snap-button placket at the ankle."
        ),
        quick_actions=("Double-stitch curved crotch seam", "Verify vertical grainline to selvedge", "Review Lesson 12"),
        related_lesson=12,
    ),
    _KnowledgeTopic(
        topic_id="fabric_shrinkage",
        title="Raw Cloth Selection, Shrinkage, One-Way Prints & Cutting Layout",
        keywords=("fabric", "cloth", "shrink", "pre-wash", "cotton", "silk", "rayon", "linen", "chiffon", "nap", "print", "metre", "meter", "pana", "width"),
        answer=(
            "Raw cloth preparation saves more garments than any sewing trick:\n"
            "1. **Pre-Washing Shrinkage:** Cotton/Mulmul shrinks ~5–6%, Rayon/Viscose ~6–8%, Linen ~5%. Soak in cool water 30 mins, shade-dry, and steam-press flat BEFORE marking chalk. Dry-clean-only silks/brocades should be lightly steam-pressed with a press cloth instead.\n"
            "2. **One-Way Prints & Velvet (Nap):** Turn ON NAVIC's 'Directional print / velvet / nap' lock so every piece stays upright at 0° (never flipped upside-down).\n"
            "3. **Needle Match:** 70/10 for chiffon/georgette/organza; 80/12 for cotton/lawn/rayon; 90/14 for linen/heavy silk."
        ),
        quick_actions=("Check Cloth Sufficiency in Studio Step 3", "Lock 0° nap for directional prints", "Review Lesson 1"),
        related_lesson=1,
    ),
    _KnowledgeTopic(
        topic_id="seam_hem_slits",
        title="Seam Allowances, Side Slits (Chak), Hem Leveling & Neck Facings",
        keywords=("seam", "allowance", "margin", "slit", "chak", "hem", "droop", "facing", "french", "fray", "press", "iron", "anarkali", "lehenga"),
        answer=(
            "Clean construction comes from margin discipline & pressing:\n"
            "1. **Standard NAVIC Margins:** Neckline = 3/8 in (9.5 mm); Shoulders & Armholes = 1/2 in (12.7 mm); Kurti & Blouse Side Seams = 1.5 in (38 mm alteration margin); Bottom Hem = 1.5–2 in.\n"
            "2. **Crisp Kurti Side Slits (Chak):** Backstitch firmly at the hip slit notch, steam-press the double 1/2-inch fold completely flat BEFORE sewing.\n"
            "3. **Flared Hems (A-Line / Anarkali / Lehenga):** Always hang flared bias garments on a hanger for 12–24 hours so bias seams relax before final hemming!"
        ),
        quick_actions=("Press every seam immediately after sewing", "Hang Anarkali/Lehenga 12–24h before hemming", "Review Lesson 5 & Lesson 7"),
        related_lesson=5,
    ),
    _KnowledgeTopic(
        topic_id="machine_troubleshoot",
        title="Sewing Machine Tension, Thread Nesting, Skipped Stitches & Needles",
        keywords=("machine", "thread", "bobbin", "nest", "tangle", "tension", "skip", "needle", "jam", "break"),
        answer=(
            "Quick 60-second sewing machine diagnostic:\n"
            "1. **Tangled Thread Loops Underneath:** 90% of the time, the top thread was threaded with the presser foot DOWN! Raise the presser foot completely and re-thread the top path from spool to needle.\n"
            "2. **Skipped Stitches:** Install a brand-new needle matching your fabric (70/10 fine for chiffon/silk, 80/12 for cotton) with the flat side of the shank facing the correct direction.\n"
            "3. **Puckered Seams on Thin Cloth:** Lower upper tension slightly (from 4 to 3) and shorten stitch length to 2.2 mm."
        ),
        quick_actions=("Re-thread top path with presser foot UP", "Replace needle every 2–3 garments", "Review Lesson 3"),
        related_lesson=3,
    ),
    _KnowledgeTopic(
        topic_id="measurements_ease",
        title="Taking Accurate Measurements & Choosing Wearing vs. Design Ease",
        keywords=("measure", "measurement", "ease", "loosing", "inch", "cm", "size", "how much", "tight", "loose", "formula"),
        answer=(
            "How NAVIC handles measurements & ease transparently:\n"
            "1. **Body First:** Always enter exact snug body numbers (zero extra fingers hidden under the tape).\n"
            "2. **Recommended Wearing Ease:** Saree Blouse = 0.5–1 in bust ease; Fitted Kurti = 2 in; Regular Kurti = 3 in; Comfort Kurti = 4 in; Pakistani Straight Suit = 4–5 in.\n"
            "3. **Exact Conversion:** NAVIC stores all records internally in millimetres (`1 in = 25.4 mm`) so switching Inches ↔ Centimetres never introduces rounding drift."
        ),
        quick_actions=("Keep body numbers separate from ease", "Inspect Formulas & QC tab in Studio", "Review Lesson 2"),
        related_lesson=2,
    ),
)


def _format_context_summary(pattern_context: dict[str, Any] | None) -> list[str]:
    """Extract verified deterministic facts from an active NAVIC PatternRun so answers stay grounded."""
    if not pattern_context:
        return []
    facts: list[str] = []
    gname = pattern_context.get("garment_name") or pattern_context.get("garment_code")
    if gname:
        facts.append(f"Active Design: {gname}")
    unit = pattern_context.get("unit_display", "in")
    fab = pattern_context.get("fabric") or {}
    if fab.get("total_main_metres"):
        facts.append(
            f"Verified Raw Cloth Requirement: {fab['total_main_metres']:.2f} m at "
            f"{fab.get('fabric_width_inches', 44):g}\" {fab.get('fabric_type_label', 'fabric')} "
            f"({fab.get('layout_mode', 'optimized')} layout, est. wastage {fab.get('cutting_wastage_pct', 0)}%)"
        )
    suff = fab.get("cloth_sufficiency")
    if isinstance(suff, dict):
        if suff.get("is_sufficient"):
            facts.append(f"Your raw cloth ({suff.get('available_metres')} m) is SUFFICIENT.")
        else:
            facts.append(
                f"Your raw cloth ({suff.get('available_metres')} m) is SHORT by "
                f"{abs(float(suff.get('shortfall_or_surplus_metres', 0))):.2f} m."
            )
    pieces = pattern_context.get("pieces") or []
    if pieces:
        piece_names = ", ".join(f"{p.get('name')} ({p.get('cut_instruction', '')})" for p in pieces[:6])
        facts.append(f"Drafted Cutting Pieces ({len(pieces)}): {piece_names}")
    qc = pattern_context.get("qc_report") or {}
    if qc:
        facts.append(
            f"Geometry & Seam QC: {'PASSED (Math Verified)' if qc.get('passed') else 'Needs Review'} "
            f"({len(qc.get('checks', []))} checks)"
        )
    meas = pattern_context.get("measurements_used_mm") or {}
    if meas:
        factor = 25.4 if unit == "in" else 10.0
        sample_m = ", ".join(
            f"{k.replace('_', ' ')}: {v / factor:.2f} {unit}"
            for k, v in list(meas.items())[:8]
            if isinstance(v, (int, float))
        )
        if sample_m:
            facts.append(f"Verified Inputs ({unit}): {sample_m}")
    return facts


def _answer_offline(question: str, pattern_context: dict[str, Any] | None) -> dict[str, Any]:
    q_lower = question.lower()
    verified_facts = _format_context_summary(pattern_context)

    scored: list[tuple[int, _KnowledgeTopic]] = []
    for topic in _MASTER_TAILOR_TOPICS:
        score = sum(2 if kw in q_lower else 0 for kw in topic.keywords)
        # Word-boundary bonus
        for word in q_lower.replace("?", " ").replace(",", " ").split():
            if len(word) >= 3 and any(word in kw or kw in word for kw in topic.keywords):
                score += 1
        if score > 0:
            scored.append((score, topic))

    scored.sort(key=lambda item: item[0], reverse=True)

    if scored:
        top = scored[0][1]
        parts: list[str] = [f"### {top.title}\n\n{top.answer}"]
        if len(scored) > 1 and scored[1][0] >= 3:
            second = scored[1][1]
            parts.append(f"\n**Related Master Tailor Guidance — {second.title}:**\n{second.answer}")
        if verified_facts:
            parts.append(
                "\n---\n**Grounded in Your Active NAVIC Pattern (Verified Math):**\n"
                + "\n".join(f"- {f}" for f in verified_facts)
            )
        return {
            "provider_used": "offline",
            "model_used": "navic-deterministic-master-tailor-v1",
            "fallback_notice": None,
            "answer": "\n".join(parts),
            "verified_facts": verified_facts,
            "quick_actions": list(top.quick_actions),
            "related_lesson": top.related_lesson,
        }

    # Helpful structured master tailor response even for broad/open questions
    intro = (
        "### NAVIC Offline Master Tailor Guidance\n\n"
        "I am running in **100% Free Offline Deterministic Mode** (no paid API required). "
        "Here is how I can help right away:\n"
        "- **Fit Troubleshooting:** Ask about *slipping shoulders*, *armhole pulling*, *sleeve puckers*, *blouse bust darts/gaping*, or *trouser/salwar crotch fit*.\n"
        "- **Raw Cloth & Cutting:** Ask about *cotton/rayon shrinkage*, *one-way print nap lock*, *45° bias cutting*, or *how much fabric is needed*.\n"
        "- **Construction & Machine Help:** Ask about *kurti side slits (chak)*, *French seams*, *neckline facings*, or *sewing machine tension/bobbin tangles*.\n"
        "- **Want Conversational Local AI?** You can optionally connect a free local **Ollama** model (like `llama3.1` or `qwen2.5`) in the AI Settings drawer above."
    )
    if verified_facts:
        intro += "\n\n---\n**Your Active Pattern Summary (Verified Math):**\n" + "\n".join(f"- {f}" for f in verified_facts)
    return {
        "provider_used": "offline",
        "model_used": "navic-deterministic-master-tailor-v1",
        "fallback_notice": None,
        "answer": intro,
        "verified_facts": verified_facts,
        "quick_actions": [
            "Ask: Why is my blouse shoulder slipping?",
            "Ask: How do I sew pucker-free sleeves?",
            "Ask: How much shrinkage for 44\" cotton?",
        ],
        "related_lesson": 1,
    }


def _call_external_llm(
    question: str,
    config: AIProviderConfig,
    verified_facts: list[str],
    history: list[dict[str, str]] | None = None,
) -> str:
    """Call user-configured local Ollama or OpenAI-compatible chat endpoint strictly grounded in NAVIC math."""
    system_prompt = (
        "You are NAVIC, a patient Indian & Western Master Tailor with 30+ years of cutting and stitching experience. "
        "Speak clearly for beginners, give practical exact step-by-step advice, and NEVER invent or silently alter "
        "customer measurements or cutting dimensions. Clearly distinguish verified NAVIC pattern math from advisory tips."
    )
    if verified_facts:
        system_prompt += "\n\nVERIFIED ACTIVE PATTERN FACTS (DO NOT ALTER THESE NUMBERS):\n" + "\n".join(
            f"- {f}" for f in verified_facts
        )

    messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
    for h in (history or [])[-6:]:
        if h.get("role") in ("user", "assistant") and h.get("content"):
            messages.append({"role": h["role"], "content": str(h["content"])[:1500]})
    messages.append({"role": "user", "content": question})

    if config.provider == "ollama":
        base = (config.base_url or "http://127.0.0.1:11434").rstrip("/")
        url = f"{base}/api/chat"
        payload = {
            "model": config.model_name or "llama3.1",
            "messages": messages,
            "stream": False,
        }
        headers = {"Content-Type": "application/json"}
    else:
        if not config.base_url:
            raise ValueError("base_url is required for openai_compatible provider")
        base = config.base_url.rstrip("/")
        url = base if base.endswith("/chat/completions") else f"{base}/chat/completions"
        payload = {
            "model": config.model_name or "gpt-4o-mini",
            "messages": messages,
            "temperature": 0.3,
        }
        headers = {"Content-Type": "application/json"}
        if config.api_key:
            headers["Authorization"] = f"Bearer {config.api_key}"

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=config.timeout_seconds) as resp:
        raw = json.loads(resp.read().decode("utf-8"))

    if config.provider == "ollama":
        content = raw.get("message", {}).get("content")
    else:
        choices = raw.get("choices") or []
        content = choices[0].get("message", {}).get("content") if choices else None

    if not content or not isinstance(content, str):
        raise ValueError("Provider returned empty response")
    return content.strip()


def ask_master_tailor(
    question: str,
    *,
    pattern_context: dict[str, Any] | None = None,
    provider_config: AIProviderConfig | None = None,
    history: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """Answer a tailoring question using Offline Deterministic Mode or optional Ollama/OpenAI-compatible LLM."""
    cfg = provider_config or AIProviderConfig(provider="offline")
    verified_facts = _format_context_summary(pattern_context)

    if cfg.provider == "offline":
        return _answer_offline(question, pattern_context)

    try:
        llm_answer = _call_external_llm(question, cfg, verified_facts, history=history)
        offline_ref = _answer_offline(question, pattern_context)
        return {
            "provider_used": cfg.provider,
            "model_used": cfg.model_name or ("llama3.1" if cfg.provider == "ollama" else "custom-model"),
            "fallback_notice": None,
            "answer": llm_answer,
            "verified_facts": verified_facts,
            "quick_actions": offline_ref["quick_actions"],
            "related_lesson": offline_ref["related_lesson"],
        }
    except (urllib.error.URLError, TimeoutError, ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        fallback = _answer_offline(question, pattern_context)
        fallback["fallback_notice"] = (
            f"Could not reach configured {cfg.provider} provider ({exc.__class__.__name__}). "
            "Answered seamlessly using NAVIC's Free Offline Deterministic Master Tailor."
        )
        return fallback
