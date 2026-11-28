# SPDX-License-Identifier: LGPL-3.0-or-later
"""Personalized, exact-dimension execution guide generator (Raw Cloth -> Cutting -> Stitching -> Final Product).

Generates step-by-step instructions populated with the user's ACTUAL calculated
pattern dimensions plus clean original technical SVG diagrams for each stage.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from navic_patterns.geometry import fmt_mm
from navic_patterns.models import DraftedPattern


@dataclass(frozen=True)
class ExecutionStep:
    step_number: int
    stage: str  # prep_fold | mark_cut | stitch | finish_qc
    title: str
    instructions: str
    tools: tuple[str, ...]
    estimated_minutes: int
    common_mistake: str
    checkpoint: str
    diagram_svg: str


def _svg_wrapper(title: str, inner: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 170" '
        f'class="w-full h-auto rounded-xl border border-[#E6DDD0] bg-[#FCF9F4]" '
        f'role="img" aria-label="{title}">'
        f'<rect x="0" y="0" width="360" height="170" fill="#FCF9F4" />'
        f"{inner}"
        f'<text x="12" y="158" font-size="10" font-weight="700" fill="#665D54">{title}</text>'
        "</svg>"
    )


def _diagram_fold_cloth(width_label: str) -> str:
    return _svg_wrapper(
        "Fabric Fold & Grainline Setup",
        f"""
        <rect x="28" y="24" width="130" height="106" rx="4" fill="#F2EBE0" stroke="#1B314C" stroke-width="1.8" />
        <line x1="28" y1="24" x2="28" y2="130" stroke="#9E3A26" stroke-width="3.5" stroke-dasharray="7 3" />
        <text x="16" y="77" font-size="9" font-weight="800" fill="#9E3A26" transform="rotate(-90 16 77)" text-anchor="middle">FOLD EDGE</text>
        <line x1="158" y1="24" x2="158" y2="130" stroke="#236B4A" stroke-width="2" />
        <text x="170" y="77" font-size="9" font-weight="700" fill="#236B4A" transform="rotate(-90 170 77)" text-anchor="middle">SELVEDGE</text>
        <line x1="34" y1="74" x2="152" y2="74" stroke="#B57D24" stroke-width="1.8" stroke-dasharray="4 3" />
        <text x="93" y="68" font-size="9.2" font-weight="800" fill="#8F6119" text-anchor="middle">{width_label}</text>
        <rect x="206" y="34" width="130" height="86" rx="8" fill="#FFFFFF" stroke="#D7E3F0" stroke-width="1.2" />
        <text x="271" y="58" font-size="11" font-weight="800" fill="#1B314C" text-anchor="middle">Right Sides Inside</text>
        <text x="271" y="76" font-size="9.5" fill="#574E45" text-anchor="middle">Mark chalk on WRONG side</text>
        <text x="271" y="94" font-size="9.5" fill="#574E45" text-anchor="middle">Iron flat before cutting</text>
        <text x="271" y="110" font-size="9.5" font-weight="700" fill="#9E3A26" text-anchor="middle">Pin corners so cloth won't slip</text>
        """,
    )


def _diagram_neckline_shoulder() -> str:
    return _svg_wrapper(
        "Neckline Facing & Shoulder Join",
        """
        <path d="M55 34 L95 34 Q118 82 141 34 L181 34 L196 125 L40 125 Z" fill="#FFFFFF" stroke="#1B314C" stroke-width="2" />
        <path d="M95 34 Q118 82 141 34" fill="none" stroke="#9E3A26" stroke-width="2.4" stroke-dasharray="5 3" />
        <line x1="104" y1="52" x2="96" y2="57" stroke="#B57D24" stroke-width="1.6" />
        <line x1="118" y1="62" x2="118" y2="70" stroke="#B57D24" stroke-width="1.6" />
        <line x1="132" y1="52" x2="140" y2="57" stroke="#B57D24" stroke-width="1.6" />
        <text x="118" y="94" font-size="9.5" font-weight="700" fill="#9E3A26" text-anchor="middle">Small clips on curve</text>
        <line x1="55" y1="34" x2="95" y2="34" stroke="#236B4A" stroke-width="3.2" />
        <line x1="141" y1="34" x2="181" y2="34" stroke="#236B4A" stroke-width="3.2" />
        <text x="272" y="56" font-size="11" font-weight="800" fill="#1B314C" text-anchor="middle">1. Stitch Facing</text>
        <text x="272" y="74" font-size="9.5" fill="#574E45" text-anchor="middle">2. Snip curve every 1 cm</text>
        <text x="272" y="92" font-size="9.5" fill="#574E45" text-anchor="middle">3. Turn &amp; press flat</text>
        <text x="272" y="110" font-size="9.5" font-weight="700" fill="#236B4A" text-anchor="middle">4. Join shoulders 1/2" seam</text>
        """,
    )


def _diagram_sleeve_setting() -> str:
    return _svg_wrapper(
        "Sleeve Cap Alignment to Armhole",
        """
        <path d="M40 36 Q105 92 170 36" fill="none" stroke="#1B314C" stroke-width="2.5" />
        <path d="M46 112 Q105 56 164 112" fill="#F9E2DC" fill-opacity="0.45" stroke="#9E3A26" stroke-width="2.2" stroke-dasharray="5 3" />
        <circle cx="105" cy="74" r="5" fill="#B57D24" />
        <text x="105" y="26" font-size="10" font-weight="700" fill="#1B314C" text-anchor="middle">Shoulder Seam = Sleeve Apex Notch</text>
        <text x="58" y="128" font-size="9.5" font-weight="700" fill="#9E3A26">Back (2 notches)</text>
        <text x="148" y="128" font-size="9.5" font-weight="700" fill="#236B4A">Front (1 notch)</text>
        <rect x="204" y="34" width="142" height="88" rx="8" fill="#FFFFFF" stroke="#D7E3F0" stroke-width="1.2" />
        <text x="275" y="56" font-size="10.5" font-weight="800" fill="#1B314C" text-anchor="middle">Pin Apex First!</text>
        <text x="275" y="74" font-size="9.2" fill="#574E45" text-anchor="middle">Match Front (1) to Front</text>
        <text x="275" y="90" font-size="9.2" fill="#574E45" text-anchor="middle">Ease fullness over top cap</text>
        <text x="275" y="106" font-size="9.2" font-weight="700" fill="#9E3A26" text-anchor="middle">Stitch 1/2" seam smoothly</text>
        """,
    )


def _diagram_side_slits_hem() -> str:
    return _svg_wrapper(
        "Side Seam, Slit (Chalk) & Double-Fold Hem",
        """
        <rect x="44" y="24" width="126" height="106" fill="#FFFFFF" stroke="#1B314C" stroke-width="2" />
        <line x1="60" y1="24" x2="60" y2="82" stroke="#236B4A" stroke-width="2.6" stroke-dasharray="5 3" />
        <line x1="154" y1="24" x2="154" y2="82" stroke="#236B4A" stroke-width="2.6" stroke-dasharray="5 3" />
        <circle cx="60" cy="82" r="4.5" fill="#9E3A26" />
        <circle cx="154" cy="82" r="4.5" fill="#9E3A26" />
        <text x="107" y="84" font-size="9.5" font-weight="800" fill="#9E3A26" text-anchor="middle">BACKSTITCH AT HIP NOTCH</text>
        <line x1="44" y1="118" x2="170" y2="118" stroke="#B57D24" stroke-width="2" stroke-dasharray="4 2" />
        <text x="107" y="113" font-size="9" font-weight="700" fill="#8F6119" text-anchor="middle">Double-fold hem turn</text>
        <text x="268" y="54" font-size="10.5" font-weight="800" fill="#1B314C" text-anchor="middle">Crisp Side Slits</text>
        <text x="268" y="72" font-size="9.2" fill="#574E45" text-anchor="middle">Stop &amp; lock-stitch at Hip</text>
        <text x="268" y="88" font-size="9.2" fill="#574E45" text-anchor="middle">Double-fold raw slit edge</text>
        <text x="268" y="104" font-size="9.2" font-weight="700" fill="#236B4A" text-anchor="middle">Steam press flat!</text>
        """,
    )


def _diagram_salwar_pleats(pleats_count: int) -> str:
    return _svg_wrapper(
        "Salwar Belt & Knife Pleats Assembly",
        f"""
        <rect x="34" y="24" width="150" height="32" fill="#D7E3F0" stroke="#1B314C" stroke-width="2" />
        <text x="109" y="44" font-size="10.5" font-weight="800" fill="#1B314C" text-anchor="middle">WAIST BELT</text>
        <path d="M34 56 L184 56 L194 128 L24 128 Z" fill="#FFFFFF" stroke="#1B314C" stroke-width="2" />
        <line x1="72" y1="56" x2="66" y2="108" stroke="#9E3A26" stroke-width="1.6" />
        <line x1="88" y1="56" x2="84" y2="108" stroke="#9E3A26" stroke-width="1.6" />
        <line x1="104" y1="56" x2="104" y2="108" stroke="#236B4A" stroke-width="2.2" stroke-dasharray="4 2" />
        <line x1="120" y1="56" x2="124" y2="108" stroke="#9E3A26" stroke-width="1.6" />
        <line x1="136" y1="56" x2="142" y2="108" stroke="#9E3A26" stroke-width="1.6" />
        <text x="275" y="54" font-size="10.5" font-weight="800" fill="#1B314C" text-anchor="middle">~{pleats_count} Pleats / Side</text>
        <text x="275" y="72" font-size="9.2" fill="#574E45" text-anchor="middle">Face all front pleats</text>
        <text x="275" y="88" font-size="9.2" fill="#574E45" text-anchor="middle">toward Center Front seam</text>
        <text x="275" y="106" font-size="9.2" font-weight="700" fill="#9E3A26" text-anchor="middle">Pin &amp; baste before belt join</text>
        """,
    )


def _diagram_blouse_shaping(is_princess: bool) -> str:
    if is_princess:
        return _svg_wrapper(
            "Princess Seam Joining Over Bust Curve",
            """
            <path d="M40 28 L102 28 Q112 72 96 126 L40 126 Z" fill="#FFFFFF" stroke="#1B314C" stroke-width="2" />
            <path d="M124 28 L178 44 L170 126 L116 126 Q132 74 124 28 Z" fill="#F9E2DC" fill-opacity="0.45" stroke="#9E3A26" stroke-width="2" />
            <circle cx="105" cy="74" r="4.5" fill="#B57D24" />
            <circle cx="127" cy="74" r="4.5" fill="#B57D24" />
            <text x="268" y="52" font-size="10.5" font-weight="800" fill="#1B314C" text-anchor="middle">Match Apex Notches</text>
            <text x="268" y="70" font-size="9.2" fill="#574E45" text-anchor="middle">Stitch bottom-to-armhole</text>
            <text x="268" y="86" font-size="9.2" fill="#574E45" text-anchor="middle">Clip curved seam gently</text>
            <text x="268" y="104" font-size="9.2" font-weight="700" fill="#236B4A" text-anchor="middle">Press seam toward side</text>
            """,
        )
    return _svg_wrapper(
        "Classic 4-Dart Saree Blouse Shaping",
        """
        <rect x="44" y="26" width="128" height="104" rx="4" fill="#FFFFFF" stroke="#1B314C" stroke-width="2" />
        <polygon points="88,130 100,82 112,130" fill="#9E3A26" fill-opacity="0.2" stroke="#9E3A26" stroke-width="1.6" />
        <polygon points="44,72 82,78 44,84" fill="#9E3A26" fill-opacity="0.2" stroke="#9E3A26" stroke-width="1.6" />
        <polygon points="172,88 122,82 172,100" fill="#9E3A26" fill-opacity="0.2" stroke="#9E3A26" stroke-width="1.6" />
        <polygon points="154,36 116,66 164,46" fill="#9E3A26" fill-opacity="0.2" stroke="#9E3A26" stroke-width="1.6" />
        <circle cx="100" cy="78" r="10" fill="none" stroke="#B57D24" stroke-width="1.5" stroke-dasharray="3 2" />
        <text x="268" y="52" font-size="10.5" font-weight="800" fill="#1B314C" text-anchor="middle">Taper Darts to Zero</text>
        <text x="268" y="70" font-size="9.2" fill="#574E45" text-anchor="middle">Stop 1 in from Bust Point</text>
        <text x="268" y="86" font-size="9.2" fill="#574E45" text-anchor="middle">Leave thread tails, tie knots</text>
        <text x="268" y="104" font-size="9.2" font-weight="700" fill="#9E3A26" text-anchor="middle">Never backstitch dart tips!</text>
        """,
    )


def build_execution_guide(
    pattern: DraftedPattern,
    fabric_width_mm: float,
    fabric_type: str,
    total_metres: float,
) -> dict:
    """Build a complete Raw Cloth -> Cutting -> Stitching -> QC Execution Guide with exact numbers."""
    u = pattern.unit_display
    fw_str = fmt_mm(fabric_width_mm, u)
    half_fw_str = fmt_mm(fabric_width_mm / 2.0, u)
    steps: list[ExecutionStep] = []

    # Universal Stage 1: Raw Cloth Prep
    steps.append(
        ExecutionStep(
            step_number=1,
            stage="prep_fold",
            title=f"Pre-wash, Iron & Fold Your {fw_str} {fabric_type.title()} Raw Cloth",
            instructions=(
                f"You need approximately {total_metres:.2f} metres of {fw_str} wide {fabric_type}. "
                f"Pre-wash natural fabrics (cotton/rayon/linen) so shrinkage happens before cutting. "
                f"Steam-iron completely flat, align the two selvedges neatly (right sides facing inside), "
                f"creating a smooth lengthwise fold ({half_fw_str} wide). Always mark chalk on the WRONG side."
            ),
            tools=("Steam iron", "Flat cutting table", "Glass-head pins", "Measuring tape"),
            estimated_minutes=15,
            common_mistake="Cutting wrinkled or unwashed cotton cloth — the finished garment will shrink 1–2 inches after its first wash.",
            checkpoint="Selvedges align evenly with zero diagonal twist and zero creases along the fold.",
            diagram_svg=_diagram_fold_cloth(f"Folded: {half_fw_str}"),
        )
    )

    if pattern.garment_code in ("straight_kurti", "a_line_kurti"):
        is_a_line = bool(pattern.extra_metadata.get("is_a_line"))
        has_sleeves = bool(pattern.extra_metadata.get("has_sleeves"))
        side_sa = fmt_mm(pattern.design_options.side_seam_allowance_mm, u)
        hem_sa = fmt_mm(pattern.design_options.hem_allowance_mm, u)

        steps.extend(
            [
                ExecutionStep(
                    step_number=2,
                    stage="mark_cut",
                    title="Mark & Cut Front, Back, Facings & Sleeves in Order",
                    instructions=(
                        "Lay out pieces using the Cutting Layout below (or draft directly on folded cloth using the Chalk Marking Table). "
                        "Pin firmly, cut Back and Front along the outer dashed cutting lines (which already include "
                        f"{side_sa} side-seam margin and {hem_sa} hem allowance). Separate Back, then scoop Front armhole 0.5 in deeper. "
                        "Snip tiny 3 mm notches at waist, hip/slit mark, and sleeve apex."
                    ),
                    tools=("Sharp fabric shears (8–9 in)", "Tailor's chalk", "Long L-scale ruler", "Pins"),
                    estimated_minutes=25,
                    common_mistake="Cutting along the inner stitching line instead of the outer dashed cutting line, losing seam allowance.",
                    checkpoint="All pieces match cut quantities, fold edges were NOT cut open, and front/back armhole notches are snipped.",
                    diagram_svg=_diagram_fold_cloth("Outer Dashed = Cut Line"),
                ),
                ExecutionStep(
                    step_number=3,
                    stage="stitch",
                    title="Finish Front & Back Necklines, Then Join Shoulders",
                    instructions=(
                        f"Fuse lightweight buckram onto your {pattern.design_options.neckline.replace('_', ' ')} front facing and back facing. "
                        "Stitch each facing right-sides-together along the neckline at 3/8 in, snip tiny clips along the curve every 1 cm "
                        "(without cutting the stitches), turn inside, understitch, and iron flat. Join Front and Back shoulders right-sides-together at 1/2 in."
                    ),
                    tools=("Sewing machine (needle #11–14)", "Matching thread", "Small snips", "Iron"),
                    estimated_minutes=25,
                    common_mistake="Skipping curve clips on round/sweetheart necklines, causing the neckline to pull and ripple.",
                    checkpoint="Neckline lies completely flat on the table with zero puckering; shoulder seams match edge-to-edge.",
                    diagram_svg=_diagram_neckline_shoulder(),
                ),
                ExecutionStep(
                    step_number=4,
                    stage="stitch",
                    title="Sew Side Seams" + (" (Stop at Hip Slit Mark)" if not is_a_line else " (Full A-Line Flare)"),
                    instructions=(
                        f"Pin Front and Back right-sides-together matching underarm, waist notch, and hip notch. "
                        f"Stitch along your marked fitting line ({side_sa} from the cut edge). "
                        + (
                            "Lock-stitch firmly (backstitch 3 times) right at the Hip/Slit notch and leave the lower side slits open."
                            if not is_a_line
                            else "Stitch continuously down the smooth A-line flare all the way to the balanced hem corner."
                        )
                    ),
                    tools=("Sewing machine", "Tailor's chalk", "Pins"),
                    estimated_minutes=20,
                    common_mistake="Pulling the fabric while sewing curved waist-to-hip seams, creating uneven side lengths.",
                    checkpoint="Try bodice on (or measure flat): Bust, Waist, and Hip widths match your finished target within 0.25 in.",
                    diagram_svg=_diagram_side_slits_hem(),
                ),
            ]
        )

        if has_sleeves:
            steps.append(
                ExecutionStep(
                    step_number=5,
                    stage="stitch",
                    title="Hem & Attach Matched Set-In Sleeves",
                    instructions=(
                        f"Double-fold sleeve bottom hem ({hem_sa} total turn) and stitch cleanly. Close sleeve underarm seam. "
                        "Turn bodice wrong-side-out and sleeve right-side-out; slip sleeve inside armhole. "
                        "Pin Shoulder Apex notch to shoulder seam, underarm seam to side seam, and Front (1 notch) to Front armhole. "
                        "Ease the slight fullness smoothly over the top cap and stitch at 1/2 in."
                    ),
                    tools=("Sewing machine", "Pins", "Seam ripper (just in case)"),
                    estimated_minutes=30,
                    common_mistake="Attaching the left sleeve to the right armhole (always verify single front notch aligns with Front bodice!).",
                    checkpoint="Sleeve hangs smoothly with zero vertical pull creases across the bicep or armhole.",
                    diagram_svg=_diagram_sleeve_setting(),
                )
            )

        steps.append(
            ExecutionStep(
                step_number=len(steps) + 1,
                stage="finish_qc",
                title=("Finish Side Slits (Chalk), Bottom Hem & Final Press" if not is_a_line else "Finish Curved A-Line Hem & Final Press"),
                instructions=(
                    (
                        "Double-fold both side slit margins neatly (0.5 in + 0.5 in), pin, and topstitch cleanly around the hip slit corner. "
                        f"Double-fold the bottom hem ({hem_sa} total) and press firmly with steam."
                    )
                    if not is_a_line
                    else (
                        f"Turn a narrow double fold along the curved A-line hem ({hem_sa} total — narrow 0.5 in turns sit flattest on curved flare) "
                        "and steam-press the entire kurti."
                    )
                ),
                tools=("Sewing machine", "Steam iron", "Thread snips"),
                estimated_minutes=25,
                common_mistake="Making a wide 1.5 in single fold on a curved A-line hem, causing twisted ripples along the bottom.",
                checkpoint="Bottom hem sits parallel to the floor; all loose threads trimmed; inside seams pressed flat.",
                diagram_svg=_diagram_side_slits_hem(),
            )
        )

    elif pattern.garment_code in ("simple_salwar", "patiala_salwar"):
        pleats = int(pattern.extra_metadata.get("approx_pleats_per_side", 8))
        poncha_str = fmt_mm(float(pattern.extra_metadata.get("poncha_flat_mm", 175.0)), u)
        steps.extend(
            [
                ExecutionStep(
                    step_number=2,
                    stage="mark_cut",
                    title="Cut Belt (1 on Fold), Pallas (2), Kalis (4) & Poncha Strips (2)",
                    instructions=(
                        "Cut the Waist Belt rectangle first from the top end of your folded cloth. "
                        "Next cut 2 straight Palla panels, then lay the 4 Flared Kali panels in inverted interlocking pairs "
                        "on the folded cloth to minimize fabric waste. Cut 2 buckram strips for crisp ankle ponchas."
                    ),
                    tools=("Fabric shears", "Tailor's chalk", "Long ruler", "Buckram/canvas strip"),
                    estimated_minutes=25,
                    common_mistake="Cutting all 4 kalis right-side-up in one direction and wasting 0.5+ metres of cloth.",
                    checkpoint="Every kali's straight edge matches the exact vertical length of the palla.",
                    diagram_svg=_diagram_fold_cloth("Interlock Inverted Kalis"),
                ),
                ExecutionStep(
                    step_number=3,
                    stage="stitch",
                    title="Join Kalis to Pallas & Close Front/Back Crotch Seams (Aasan)",
                    instructions=(
                        "For each leg, stitch 1 Kali to the left edge and 1 Kali to the right edge of 1 Palla (1/2 in seam). "
                        "Place the two completed leg units right-sides-together and stitch both the Front and Back crotch (aasan) seams at 3/4 in; reinforce with a double row of stitching."
                    ),
                    tools=("Sewing machine", "Pins"),
                    estimated_minutes=25,
                    common_mistake="Forgetting to reinforce the crotch seam — always double-stitch the aasan for sitting durability.",
                    checkpoint="Both legs open cleanly into one wide continuous waist loop.",
                    diagram_svg=_diagram_salwar_pleats(pleats),
                ),
                ExecutionStep(
                    step_number=4,
                    stage="stitch",
                    title=f"Prepare Waist Belt (Nefa) & Fold ~{pleats} Knife Pleats Per Side",
                    instructions=(
                        "Close the Waist Belt side seam leaving a 1.5 in opening at the top for the drawstring (nada), then fold the 2 in top nefa casing and stitch cleanly. "
                        f"Along the top edge of the lower salwar, pin ~{pleats} crisp 1.5 in knife pleats on each side of the center-front seam (all facing toward center front) plus 2 small back pleats so the waist loop matches the Belt width exactly. Stitch Belt to pleated lower body at 1/2 in and topstitch."
                    ),
                    tools=("Sewing machine", "Lots of pins", "Iron"),
                    estimated_minutes=35,
                    common_mistake="Facing left and right pleats in the same direction instead of symmetrically toward the center front.",
                    checkpoint="Pleated waist matches belt circumference with zero stretching; center-front & center-back seams align perfectly.",
                    diagram_svg=_diagram_salwar_pleats(pleats),
                ),
                ExecutionStep(
                    step_number=5,
                    stage="finish_qc",
                    title=f"Stitch Stiffened Poncha ({poncha_str} Flat) & Close Inseam",
                    instructions=(
                        "Wrap buckram strip inside matching poncha cloth, stitch to the bottom hem of each leg, turn inside, and sew 4–6 decorative parallel or wave stitch lines. "
                        f"Fold legs right-sides-together, mark your finished flat poncha width ({poncha_str}), and sew the continuous inseam from left ankle up through crotch to right ankle."
                    ),
                    tools=("Sewing machine", "Buckram strip", "Steam iron"),
                    estimated_minutes=30,
                    common_mistake="Making the inseam angle too abrupt at the crotch junction — curve gently through the crotch seam.",
                    checkpoint="Both ponchas measure identical width; crotch intersections align cleanly; drawstring slides smoothly.",
                    diagram_svg=_diagram_side_slits_hem(),
                ),
            ]
        )

    else:
        # Classic 4-Dart Saree Blouse & Princess-Cut Blouse
        is_princess = bool(pattern.extra_metadata.get("is_princess"))
        has_sleeves = bool(pattern.extra_metadata.get("has_sleeves"))
        hook_label = "Center Front" if pattern.design_options.hook_side == "front_hook" else "Center Back"

        steps.extend(
            [
                ExecutionStep(
                    step_number=2,
                    stage="mark_cut",
                    title="Cut Blouse Panels, Lining (if used), Plackets & 45° Bias Strip",
                    instructions=(
                        "Cut Back, Front panel(s), Sleeves, and 2 Hook/Eye placket strips along the outer cutting lines. "
                        "Cut the 1.5 in neckline bias strip (ureb patti) strictly at a 45° diagonal angle so it stretches smoothly around curved necklines. "
                        "Transfer bust-point apex and dart/notch marks carefully to the wrong side using chalk."
                    ),
                    tools=("Sharp fabric shears", "Tailor's chalk", "Tracing wheel / pins"),
                    estimated_minutes=25,
                    common_mistake="Cutting neck finishing strips on straight grain instead of 45° bias — straight strips pucker on round blouse necks.",
                    checkpoint="Bust apex notch/marks match symmetrically on left and right front pieces.",
                    diagram_svg=_diagram_fold_cloth("Cut Neck Strip at 45° Bias"),
                ),
                ExecutionStep(
                    step_number=3,
                    stage="stitch",
                    title=("Join Princess Front Panels Over Bust Curve" if is_princess else "Stitch All 4 Front Darts & Back Waist Darts"),
                    instructions=(
                        (
                            "Pin Princess Center Front to Princess Side Front right-sides-together, aligning the Bust Apex notch first. "
                            "Stitch smoothly from waist up to armhole at 1/2 in without stretching the bias curve. Clip tiny snips along the curved allowance and press toward the side."
                        )
                        if is_princess
                        else (
                            "Fold each of the 4 front darts accurately (main waist dart first, then CF, side, and armhole darts) plus the 2 back waist darts. "
                            "Stitch from the wide base tapering smoothly to zero right at the dart tip. Leave 3 in thread tails and hand-knot instead of backstitching at the tip."
                        )
                    ),
                    tools=("Sewing machine", "Pins", "Tailor's ham / rolled towel for pressing"),
                    estimated_minutes=35,
                    common_mistake="Backstitching on dart tips (creates sharp pointy bubbles) or stretching the curved princess seam.",
                    checkpoint="Both bust cups sit smoothly symmetrical over a rolled towel with zero puckers at the apex.",
                    diagram_svg=_diagram_blouse_shaping(is_princess),
                ),
                ExecutionStep(
                    step_number=4,
                    stage="stitch",
                    title=f"Attach {hook_label} Hook & Eye Plackets, Join Shoulders & Bias-Finish Neckline",
                    instructions=(
                        f"Stitch the inward-folded hook placket to the right {hook_label} edge and the extended eye placket to the left edge. "
                        "Join Front and Back shoulders at 1/2 in (slightly angling 3 mm inward at the neckline edge to prevent shoulder slipping on deep back necks!). "
                        "Fold your 45° bias strip, stitch along the neckline at 1/4 in, clip curves, turn inside, and finish neatly by hand hemming (turpai) or topstitching."
                    ),
                    tools=("Sewing machine", "Hand-sewing needle", "Iron"),
                    estimated_minutes=35,
                    common_mistake="Pulling the neckline while stitching bias tape — gently stretch the bias tape slightly on inner curves instead.",
                    checkpoint="Placket lengths match exactly from neckline to waist; neckline lies flat without gaping.",
                    diagram_svg=_diagram_neckline_shoulder(),
                ),
            ]
        )

        if has_sleeves:
            steps.append(
                ExecutionStep(
                    step_number=5,
                    stage="stitch",
                    title="Attach Fitted Blouse Sleeves & Sew Side Fitting Seams",
                    instructions=(
                        "Finish sleeve hems neatly. Pin sleeve apex notch to shoulder seam (matching single front notch to Front armhole) and stitch smoothly at 1/2 in. "
                        "Press seams, then stitch side seams from sleeve mohri down through underarm to blouse waist along your exact fitting line — add 2 extra parallel alteration stitch lines 1/4 in apart inside the margin."
                    ),
                    tools=("Sewing machine", "Pins", "Measuring tape"),
                    estimated_minutes=35,
                    common_mistake="Skipping extra parallel side-seam stitching lines — Indian blouses rely on 1.5 in side margins for easy future resizing.",
                    checkpoint="Armholes sit comfortably without digging in; side seams align smoothly at underarm intersection.",
                    diagram_svg=_diagram_sleeve_setting(),
                )
            )

        steps.append(
            ExecutionStep(
                step_number=len(steps) + 1,
                stage="finish_qc",
                title="Finish Bottom Waistband (Kamar Patti), Sew Hooks/Eyes & Final Press",
                instructions=(
                    "Attach a 1.5 in straight kamar patti (waist facing strip) along the bottom edge, fold completely inside, and hand-hem (turpai) neatly. "
                    "Mark 5 evenly spaced hook & eye positions along the plackets, hand-sew securely, attach back dori/tie if back neck is deeper than 8 in, and steam-press."
                ),
                tools=("Hand needle & strong thread", "Metal hooks (5)", "Steam iron"),
                estimated_minutes=25,
                common_mistake="Placing top hook too low below the neckline corner, allowing the placket top to gape open.",
                checkpoint="Plackets overlap smoothly with zero gaps between hooks; shoulders stay securely in place.",
                diagram_svg=_diagram_side_slits_hem(),
            )
        )

    final_checklist = [
        "All raw edges trimmed neatly and pressed flat with steam.",
        "Seam intersections (underarms, shoulders, crotch/belt) align within 3 mm.",
        "Neckline and armholes sit flat without gaping, twisting, or pulling.",
        "Left and right symmetry verified (hem length, sleeves, darts/pleats, plackets).",
        "Physical fit test recommended on inexpensive cotton/muslin toile before cutting expensive silk/embroidered fabric.",
    ]

    return {
        "total_estimated_minutes": sum(s.estimated_minutes for s in steps),
        "steps": [asdict(s) for s in steps],
        "final_quality_checklist": final_checklist,
    }
