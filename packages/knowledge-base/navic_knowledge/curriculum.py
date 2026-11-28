# SPDX-License-Identifier: CC-BY-SA-4.0
"""NAVIC 14-Lesson Beginner Tailoring Academy Curriculum.

Structured zero-to-mastery curriculum taking an absolute beginner from understanding
raw cloth grainlines and sewing-machine paper drills all the way through stitching
complete Indian & Western garments and performing precision fit alterations.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class QuizQuestion:
    id: str
    question: str
    options: tuple[str, ...]
    correct_index: int
    explanation: str


@dataclass(frozen=True)
class Lesson:
    lesson_number: int
    module: str
    title: str
    hindi_subtitle: str
    estimated_minutes: int
    difficulty: str
    summary: str
    objectives: tuple[str, ...]
    materials_needed: tuple[str, ...]
    key_concepts: tuple[tuple[str, str], ...]  # (Term, Clear Beginner Explanation)
    step_by_step_practice: tuple[str, ...]
    pro_tailor_tip: str
    common_mistake: str
    diagram_svg: str
    practice_garment_code: str | None
    quiz: tuple[QuizQuestion, ...]


def _lesson_svg(title: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 175" '
        f'class="w-full h-auto rounded-xl border border-[#E6DDD0] bg-[#FCF9F4]" '
        f'role="img" aria-label="{title}">'
        f'<rect x="0" y="0" width="420" height="175" fill="#FCF9F4" />'
        f"{body}"
        f'<text x="14" y="162" font-size="10.5" font-weight="700" fill="#665D54">{title}</text>'
        "</svg>"
    )


_SVG_GRAINLINE = _lesson_svg(
    "Raw Cloth Grainlines: Warp (Lengthwise), Weft (Crosswise) & 45° Bias",
    """
    <rect x="26" y="20" width="155" height="118" rx="4" fill="#F2EBE0" stroke="#1B314C" stroke-width="2" />
    <line x1="26" y1="20" x2="26" y2="138" stroke="#236B4A" stroke-width="4" />
    <line x1="181" y1="20" x2="181" y2="138" stroke="#236B4A" stroke-width="4" />
    <line x1="65" y1="30" x2="65" y2="128" stroke="#1B314C" stroke-width="2" stroke-dasharray="5 3" />
    <text x="65" y="15" font-size="9" font-weight="800" fill="#1B314C" text-anchor="middle">WARP (0°)</text>
    <line x1="36" y1="78" x2="170" y2="78" stroke="#B57D24" stroke-width="2" stroke-dasharray="4 3" />
    <text x="103" y="72" font-size="9" font-weight="800" fill="#8F6119" text-anchor="middle">WEFT (90° Crosswise)</text>
    <line x1="40" y1="126" x2="165" y2="30" stroke="#9E3A26" stroke-width="2.5" />
    <text x="128" y="114" font-size="9.5" font-weight="800" fill="#9E3A26" text-anchor="middle">45° BIAS (Ureb)</text>
    <rect x="206" y="24" width="194" height="110" rx="8" fill="#FFFFFF" stroke="#D7E3F0" stroke-width="1.2" />
    <text x="303" y="46" font-size="11" font-weight="800" fill="#1B314C" text-anchor="middle">3 Golden Grain Rules</text>
    <text x="303" y="66" font-size="9.5" fill="#574E45" text-anchor="middle">• Warp (parallel to selvedge) = Zero stretch</text>
    <text x="303" y="84" font-size="9.5" fill="#574E45" text-anchor="middle">• Weft (selvedge-to-selvedge) = Tiny give</text>
    <text x="303" y="102" font-size="9.5" font-weight="700" fill="#9E3A26" text-anchor="middle">• 45° Bias = Maximum stretch (Piping/Churidar)</text>
    <text x="303" y="120" font-size="9.2" fill="#236B4A" text-anchor="middle">Always pre-wash cotton before cutting!</text>
    """,
)

_SVG_PAPER_DRILLS = _lesson_svg(
    "Unthreaded Paper Stitching Control Drills (Straight, 90° Pivot & Curves)",
    """
    <rect x="20" y="22" width="110" height="114" rx="4" fill="#FFFFFF" stroke="#D7E3F0" stroke-width="1.5" />
    <line x1="36" y1="36" x2="36" y2="124" stroke="#1B314C" stroke-width="1.8" stroke-dasharray="4 3" />
    <line x1="60" y1="36" x2="60" y2="124" stroke="#1B314C" stroke-width="1.8" stroke-dasharray="4 3" />
    <line x1="84" y1="36" x2="84" y2="124" stroke="#1B314C" stroke-width="1.8" stroke-dasharray="4 3" />
    <line x1="108" y1="36" x2="108" y2="124" stroke="#1B314C" stroke-width="1.8" stroke-dasharray="4 3" />
    <text x="75" y="146" font-size="9" font-weight="700" fill="#1B314C" text-anchor="middle">1. Parallel Straight</text>
    <rect x="150" y="22" width="110" height="114" rx="4" fill="#FFFFFF" stroke="#D7E3F0" stroke-width="1.5" />
    <path d="M168 38 H242 V118 H178 V52 H228 V104 H192 V68 H212" fill="none" stroke="#9E3A26" stroke-width="2" stroke-dasharray="4 3" />
    <text x="205" y="146" font-size="9" font-weight="700" fill="#9E3A26" text-anchor="middle">2. Needle-Down 90° Pivot</text>
    <rect x="280" y="22" width="120" height="114" rx="4" fill="#FFFFFF" stroke="#D7E3F0" stroke-width="1.5" />
    <path d="M295 118 Q318 30 340 78 T388 40" fill="none" stroke="#236B4A" stroke-width="2.2" stroke-dasharray="4 3" />
    <path d="M295 102 Q318 55 340 94 T388 64" fill="none" stroke="#B57D24" stroke-width="1.8" stroke-dasharray="4 3" />
    <text x="340" y="146" font-size="9" font-weight="700" fill="#236B4A" text-anchor="middle">3. Smooth Armhole Curves</text>
    """,
)

_SVG_SEAMS_EASE = _lesson_svg(
    "Stitching Line vs. Cutting Line & Seam Allowance Discipline",
    """
    <rect x="24" y="24" width="175" height="112" rx="6" fill="#F2EBE0" stroke="#9E3A26" stroke-width="2.2" stroke-dasharray="7 4" />
    <rect x="44" y="42" width="135" height="76" rx="4" fill="#FFFFFF" stroke="#1B314C" stroke-width="2.4" />
    <text x="112" y="75" font-size="10.5" font-weight="800" fill="#1B314C" text-anchor="middle">SOLID = Stitch Line</text>
    <text x="112" y="92" font-size="9.5" font-weight="700" fill="#9E3A26" text-anchor="middle">DASHED = Cut Line</text>
    <rect x="218" y="24" width="182" height="112" rx="8" fill="#FFFFFF" stroke="#D7E3F0" stroke-width="1.2" />
    <text x="309" y="46" font-size="11" font-weight="800" fill="#1B314C" text-anchor="middle">Standard Margins</text>
    <text x="309" y="66" font-size="9.5" fill="#574E45" text-anchor="middle">• Neckline / Bias: 3/8" (9.5 mm)</text>
    <text x="309" y="84" font-size="9.5" fill="#574E45" text-anchor="middle">• Shoulders &amp; Armholes: 1/2" (12.7 mm)</text>
    <text x="309" y="102" font-size="9.5" font-weight="700" fill="#9E3A26" text-anchor="middle">• Kurti / Blouse Sides: 1.5" (Alteration)</text>
    <text x="309" y="120" font-size="9.5" fill="#236B4A" text-anchor="middle">• Bottom Hem Turn: 1.5"–2.0"</text>
    """,
)

_SVG_FIT_DIAGNOSTIC = _lesson_svg(
    "Reading Fabric Pull Lines (Wrinkles Always Point Directly to the Tight Spot)",
    """
    <path d="M55 28 L95 28 Q115 58 135 28 L175 28 L188 130 L42 130 Z" fill="#FFFFFF" stroke="#1B314C" stroke-width="2" />
    <line x1="72" y1="68" x2="158" y2="68" stroke="#9E3A26" stroke-width="2" stroke-dasharray="4 2" />
    <line x1="70" y1="78" x2="160" y2="78" stroke="#9E3A26" stroke-width="2" stroke-dasharray="4 2" />
    <text x="115" y="106" font-size="9.5" font-weight="800" fill="#9E3A26" text-anchor="middle">Horizontal Pull = TOO TIGHT</text>
    <text x="115" y="120" font-size="8.8" fill="#236B4A" text-anchor="middle">Fix: Let out side margin</text>
    <rect x="212" y="24" width="188" height="112" rx="8" fill="#FFFFFF" stroke="#D7E3F0" stroke-width="1.2" />
    <text x="306" y="46" font-size="11" font-weight="800" fill="#1B314C" text-anchor="middle">Master Tailor Fit Map</text>
    <text x="306" y="66" font-size="9.3" fill="#574E45" text-anchor="middle">• Horizontal lines → Too narrow (add ease)</text>
    <text x="306" y="84" font-size="9.3" fill="#574E45" text-anchor="middle">• Vertical folds → Too wide (take in)</text>
    <text x="306" y="102" font-size="9.3" fill="#574E45" text-anchor="middle">• Diagonal to armhole → Deepen/scoop</text>
    <text x="306" y="120" font-size="9.3" font-weight="700" fill="#9E3A26" text-anchor="middle">• Slipping shoulder → Narrow teera</text>
    """,
)


LESSONS: tuple[Lesson, ...] = (
    # ================= MODULE 1: FOUNDATIONS (LESSONS 1–4) =================
    Lesson(
        lesson_number=1,
        module="Module 1 · Foundations",
        title="Knowing Your Raw Cloth (Grainlines, Pana & Pre-Shrinking)",
        hindi_subtitle="Kapda Samajhna (Kani, Tana-Bana aur Ureb)",
        estimated_minutes=20,
        difficulty="Absolute Beginner",
        summary="Before touching scissors, learn how woven cloth behaves: selvedges (kani), lengthwise warp grain, crosswise weft, 45° true bias (ureb), standard Indian cloth widths (36\"–60\"), and why pre-washing cotton prevents ruined garments.",
        objectives=(
            "Identify the selvedge (finished factory edge), right side, and wrong side of any cloth.",
            "Distinguish lengthwise grain (0°), crosswise grain (90°), and true bias (45°) by hand-stretch test.",
            "Pre-shrink cotton, mulmul, rayon, and linen accurately before marking chalk.",
        ),
        materials_needed=("1 metre scrap cotton cloth", "Measuring tape", "Steam iron", "Bucket of cold water"),
        key_concepts=(
            ("Selvedge (Kani)", "The tightly woven self-finished long edges on both sides of fabric straight off the bolt."),
            ("Cloth Width (Pana / Arz)", "Distance from selvedge to selvedge — commonly 36\", 44\" (standard Indian cotton), 54\", or 60\"."),
            ("True Bias (45° Ureb)", "Diagonal line at 45° to the selvedge; stretches smoothly around necklines (blouse piping) and churidar knees."),
            ("One-Way Print / Nap", "Directional prints, velvet, or border embroidery where every piece MUST face upright (0° lock)."),
        ),
        step_by_step_practice=(
            "Hold a 12-inch square of plain cotton and gently pull parallel to the selvedge (warp): feel zero stretch.",
            "Pull perpendicular to the selvedge (weft): feel a tiny spring.",
            "Pull diagonally corner-to-corner (45° bias): feel generous natural stretch — this is why blouse neck strips and churidars use bias!",
            "Soak a fresh cotton swatch in room-temperature water for 30 minutes, line-dry in shade, and press flat — notice ~5–6% shrinkage.",
        ),
        pro_tailor_tip="Never judge grainline by a store's torn or crooked cut edge! Always align the two factory selvedges cleanly edge-to-edge first.",
        common_mistake="Cutting brand-new unwashed cotton or rayon straight from the shop — after the first wash the kurti shrinks 1.5–2 inches shorter and tighter.",
        diagram_svg=_SVG_GRAINLINE,
        practice_garment_code="dupatta",
        quiz=(
            QuizQuestion(
                id="l1_q1",
                question="Which fabric direction has the MAXIMUM natural stretch for curved blouse neck strips and churidars?",
                options=("Lengthwise Warp (0°)", "Crosswise Weft (90°)", "True Diagonal Bias (45° Ureb)", "Factory Selvedge Edge"),
                correct_index=2,
                explanation="True 45° diagonal bias (ureb) gives woven fabric smooth elasticity around neck curves and knees.",
            ),
            QuizQuestion(
                id="l1_q2",
                question="Why must cotton, mulmul, and rayon be soaked and ironed BEFORE cutting?",
                options=("To make chalk darker", "So 5–7% natural shrinkage happens before cutting instead of shrinking the finished garment", "To remove selvedges", "To make fabric heavier"),
                correct_index=1,
                explanation="Natural fibers shrink noticeably on their first wash; pre-washing guarantees your tailored measurements stay accurate.",
            ),
        ),
    ),
    Lesson(
        lesson_number=2,
        module="Module 1 · Foundations",
        title="Mastering the Measuring Tape (Body vs. Ease)",
        hindi_subtitle="Naap Lena aur Loosing ka Asli Niyam",
        estimated_minutes=25,
        difficulty="Absolute Beginner",
        summary="Learn the Master Tailor golden rule: ALWAYS record exact snug body measurements separately from wearing ease (comfort) and design ease (style fullness), and check tape placement from Front, Back, and Side views.",
        objectives=(
            "Take accurate Bust, Upper Bust, Waist, Hip, Shoulder (Teera), Armhole, and Crotch Depth measurements.",
            "Explain the exact difference between Body Measurement, Wearing Ease, and Design Ease.",
            "Spot inconsistent measurements (such as Waist larger than Hip without notes) before cutting cloth.",
        ),
        materials_needed=("Flexible fiberglass measuring tape (in/cm)", "Thin cotton waist cord", "Hard flat chair (for crotch depth)"),
        key_concepts=(
            ("Body Measurement", "Exact snug measurement on the body with ZERO extra fingers hidden inside."),
            ("Wearing Ease (Comfort Loosing)", "Breathing & movement room added mathematically during pattern drafting (+2–3 in on a cotton kurti, +0.5–1 in on a fitted blouse)."),
            ("Design Ease (Style Fullness)", "Extra styling volume like Pakistani loose drape, A-line flare, or Patiala pleats."),
            ("High Point Shoulder (HPS)", "The highest bony junction where the neck meets the shoulder — every top length starts here!"),
        ),
        step_by_step_practice=(
            "Tie a thin string comfortably around the natural waist (bend sideways to find the exact crease).",
            "Measure Full Bust horizontally across the fullest point — check in a mirror that the back tape does not sag down.",
            "Measure Shoulder Width (Teera) across the upper back from one outer shoulder bone tip to the other.",
            "Enter your own or a family member's measurements into the NAVIC Customers → Measurement Studio and toggle Inches ↔ Centimetres.",
        ),
        pro_tailor_tip="Never hold 2–4 fingers inside the tape 'for loosening' — write the exact snug body number so NAVIC can reuse that profile cleanly for both a fitted blouse AND a loose Pakistani suit!",
        common_mistake="Measuring Crotch Depth (Aasan) on a soft bed or sofa — sinking into cushions adds 2 inches of fake depth and creates a sagging crotch.",
        diagram_svg=_SVG_SEAMS_EASE,
        practice_garment_code=None,
        quiz=(
            QuizQuestion(
                id="l2_q1",
                question="Where does the measuring tape start when measuring Kurti Length or Blouse Length?",
                options=("At the collarbone dip", "At the High Point Shoulder (HPS) beside the neck, running over the fullest bust", "At the outer arm bone tip", "At the underarm"),
                correct_index=1,
                explanation="Measuring from HPS over the bust ensures the front hem never rides up shorter than the back.",
            ),
            QuizQuestion(
                id="l2_q2",
                question="Why should Wearing Ease be kept separate from raw Body Measurements?",
                options=("To make math longer", "So one accurate customer body profile can draft snug blouses, regular kurtis, and loose suits without double-adding ease", "Because cm tapes don't have ease", "It is optional"),
                correct_index=1,
                explanation="Separating body size from ease prevents accidentally adding ease twice and preserves historical body tracking.",
            ),
        ),
    ),
    Lesson(
        lesson_number=3,
        module="Module 1 · Foundations",
        title="Essential Tailoring Tools & Sewing Machine Setup",
        hindi_subtitle="Silai Machine, Sui aur Zaroori Auzaar",
        estimated_minutes=20,
        difficulty="Absolute Beginner",
        summary="Set up your sewing machine safely and accurately: threading upper thread and bobbin, choosing the right needle size for cotton vs. chiffon vs. denim, balancing thread tension, and keeping fabric shears sharp.",
        objectives=(
            "Match sewing machine needle numbers (70/10, 80/12, 90/14, 100/16) to Indian & Western fabrics.",
            "Diagnose upper vs. lower thread tension loops on a scrap swatch.",
            "Maintain safe hand position, presser-foot lift habits, and dedicated fabric-only shears.",
        ),
        materials_needed=("Sewing machine", "Universal needles (70/10, 80/12, 90/14)", "Cotton thread (2 contrasting colors for tension test)", "Fabric shears + paper scissors"),
        key_concepts=(
            ("Needle Sizing", "70/10 = Chiffon/Georgette/Organza; 80/12 = Cotton/Mulmul/Lawn/Rayon; 90/14 = Silk/Linen/Suiting; 100/16 = Denim/Canvas."),
            ("Balanced Tension", "Top and bobbin threads interlock right in the middle of the fabric layers — neither side shows loose flat loops."),
            ("Stitch Length", "2.5 mm = standard seams; 3.0 mm = topstitching; 4.5 mm = basting/gathering stitches."),
            ("Tailor's L-Scale & French Curve", "Essential drafting rulers for crisp 90° right angles and smooth armhole/neckline curves."),
        ),
        step_by_step_practice=(
            "Thread the top spool with dark thread and the bobbin with light contrasting thread.",
            "Stitch a 6-inch test seam on doubled cotton scrap at stitch length 2.5 mm.",
            "Inspect BOTH sides: if dark loops appear underneath, slightly tighten upper tension dial; if light loops appear on top, loosen upper tension slightly.",
            "Practice lifting the presser foot ONLY when the needle is either fully DOWN (pivoting) or fully UP (removing cloth).",
        ),
        pro_tailor_tip="90% of 'bobbin jam' bird-nests underneath the cloth are caused by threading the top machine while the presser foot was DOWN! Always raise the presser foot before threading.",
        common_mistake="Using your fabric shears to cut paper patterns — paper dulls steel blades rapidly and causes jagged chewed fabric edges.",
        diagram_svg=_SVG_PAPER_DRILLS,
        practice_garment_code=None,
        quiz=(
            QuizQuestion(
                id="l3_q1",
                question="What is the #1 cause of tangled thread nests underneath the fabric on a sewing machine?",
                options=("Using cotton cloth", "Threading the top thread while the presser foot is DOWN (tension discs closed)", "Sewing too slowly", "Using a fresh needle"),
                correct_index=1,
                explanation="When the presser foot is down, tension discs clamp shut so the top thread never seats inside them, causing instant underneath tangles.",
            ),
            QuizQuestion(
                id="l3_q2",
                question="Which needle size is ideal for everyday Indian cotton kurtis and mulmul?",
                options=("60/8", "80/12 (Size 12/14)", "110/18 Leather", "Tapestry needle"),
                correct_index=1,
                explanation="An 80/12 universal needle glides cleanly through medium-weight cotton and rayon without leaving holes or skipping stitches.",
            ),
        ),
    ),
    Lesson(
        lesson_number=4,
        module="Module 1 · Foundations",
        title="Paper Control Drills (Master Foot Speed Before Cutting Cloth)",
        hindi_subtitle="Bina Dhaage ke Paper Par Silai Practice",
        estimated_minutes=25,
        difficulty="Absolute Beginner",
        summary="Build rock-steady sewing control without wasting a single rupee of cloth! Practice straight parallel lines, sharp 90° needle-down pivots, and smooth armhole/neckline curves on ruled paper with an unthreaded needle.",
        objectives=(
            "Maintain steady low-to-medium pedal speed without jerky starts.",
            "Watch the presser-foot guide edge — NOT the moving needle — to sew dead-straight lines.",
            "Execute crisp 90° square corners and smooth continuous curves cleanly.",
        ),
        materials_needed=("3 sheets of ruled/plain A4 paper", "Pen & ruler", "Unthreaded sewing machine with old needle"),
        key_concepts=(
            ("Presser-Foot Guiding", "Your eye tracks the right edge of the presser foot against the chalk/paper line — never stare directly at the needle tip."),
            ("Needle-Down Pivot", "Stop at a corner with the needle pierced DOWN into the paper, lift presser foot, rotate 90°, lower foot, continue."),
            ("Backstitch (Pakka Tanka)", "Sew 3 stitches forward, 3 stitches reverse, then proceed so seams never unravel at stress points."),
        ),
        step_by_step_practice=(
            "Sheet 1: Sew slowly along 10 parallel ruled lines from top to bottom, keeping needle holes strictly on the printed lines.",
            "Sheet 2: Draw a concentric square maze and stitch inward, executing crisp Needle-Down 90° pivots at every corner.",
            "Sheet 3: Draw gentle S-curves and C-curves (like armholes and necklines) and steer smoothly with both hands guiding — never pulling!",
        ),
        pro_tailor_tip="Never push or pull paper/cloth from behind the needle — let the machine's feed dogs pull the fabric while your fingertips gently steer left and right.",
        common_mistake="Staring directly at the needle instead of watching the seam-allowance mark on the needle plate — watching the needle creates wavy seams.",
        diagram_svg=_SVG_PAPER_DRILLS,
        practice_garment_code=None,
        quiz=(
            QuizQuestion(
                id="l4_q1",
                question="Where should your eyes focus to sew a dead-straight 1/2-inch seam?",
                options=("Directly on the needle tip", "On the 1/2-inch guide mark on the throat plate / presser foot edge", "On the foot pedal", "On the thread spool"),
                correct_index=1,
                explanation="Tracking the fabric edge along the throat-plate guide keeps every stitch a precise distance from the edge.",
            ),
        ),
    ),
    # ================= MODULE 2: CORE TAILORING SKILLS (LESSONS 5–9) =================
    Lesson(
        lesson_number=5,
        module="Module 2 · Core Skills",
        title="Seam Allowances, Seam Finishes & Steam Pressing Mastery",
        hindi_subtitle="Silai Margin, Interlock/French Seam aur Steam Press",
        estimated_minutes=25,
        difficulty="Beginner",
        summary="Discover the secret that separates 'homemade' from 'boutique couture': consistent seam allowances, fray-proof inside seam finishes (plain, zigzag, French seam), and pressing EVERY seam flat before crossing it with another seam.",
        objectives=(
            "Sew plain seams, zigzag/overlock edge finishes, and enclosed French seams (for sheer/silky fabrics).",
            "Apply authentic Indian boutique 1.5-inch side-seam alteration margins.",
            "Press seams open or to one side with steam immediately after every stitching step.",
        ),
        materials_needed=("4 cotton scrap rectangles (8\" × 6\")", "Steam iron & pressing cloth", "Tailor's chalk & ruler"),
        key_concepts=(
            ("Plain Pressed-Open Seam", "Standard 1/2 in or 1.5 in seam stitched right-sides-together and pressed flat open."),
            ("French Seam (Goom Silai)", "Two-pass enclosed seam that traps raw frayed edges completely inside — essential for chiffon, organza, and georgette."),
            ("Pressing vs. Ironing", "Pressing means lifting and placing the iron straight down with steam; dragging back-and-forth stretches bias curves out of shape."),
        ),
        step_by_step_practice=(
            "Sew a plain 1/2-inch seam on two cotton scraps, backstitching both ends, then press it flat first ('set the seam') before pressing open.",
            "Practice a French Seam: sew WRONG sides together at 1/4 in, trim to 1/8 in, press open, flip RIGHT sides together, press, and sew at 3/8 in — zero raw threads visible!",
            "Practice pressing a crisp 1/2-in + 1/2-in double-folded hem before stitching.",
        ),
        pro_tailor_tip="Press EVERY seam right after you sew it — never wait until the garment is finished! Once two seams cross, you can never press the hidden corner flat again.",
        common_mistake="Dragging a hot dry iron sideways across curved armholes or necklines, stretching them wavy.",
        diagram_svg=_SVG_SEAMS_EASE,
        practice_garment_code="dupatta",
        quiz=(
            QuizQuestion(
                id="l5_q1",
                question="Which inside seam finish completely encloses raw edges for delicate sheer fabrics like organza or chiffon?",
                options=("Raw unfinished seam", "French Seam (Goom Silai)", "Double basting", "Only cutting with shears"),
                correct_index=1,
                explanation="A French seam encloses the raw edges inside a narrow stitched tunnel so delicate fabrics never fray or show ugly edges.",
            ),
        ),
    ),
    Lesson(
        lesson_number=6,
        module="Module 2 · Core Skills",
        title="Chalk Drafting on Cloth & Reading Cutting Patterns",
        hindi_subtitle="Chalk Marking, Fold Edge aur Notch Symbols",
        estimated_minutes=25,
        difficulty="Beginner",
        summary="Learn how to translate NAVIC's Cutting Shapes and Chalk-on-Cloth Tables directly onto raw cloth (with or without a printer!): aligning Fold Edges, transferring Notches cleanly, and verifying 1:1 PDF calibration squares.",
        objectives=(
            "Distinguish Solid Stitching Lines from Dashed Cutting Lines on every NAVIC pattern.",
            "Align 'Cut on Fold' pieces flush against the fabric fold without accidentally cutting the fold.",
            "Snip clean 3 mm seam notches (waist, hip slit, front armhole 1 notch, back armhole 2 notches).",
        ),
        materials_needed=("Tailor's chalk (wax/clay)", "L-scale ruler", "Pins", "Printed 1:1 NAVIC PDF page (optional)"),
        key_concepts=(
            ("Cut on Fold (Band Bhaag)", "Zero seam allowance on the fold edge — unfolding reveals a symmetrical left + right piece."),
            ("Notches (Chote Cut)", "Tiny 3 mm snips inside the seam allowance: 1 notch = Front, 2 notches = Back, plus Waist & Slit alignment marks."),
            ("1:1 Scale Calibration", "Always measure the 5 cm × 5 cm and 2\" × 2\" squares on page 1 of a printed PDF with a physical ruler before cutting."),
        ),
        step_by_step_practice=(
            "Open NAVIC Cut & Stitch Studio, generate a Straight-Cut Kurti, and switch between 'Cutting Shapes (SVG)' and 'Chalk-on-Cloth Table'.",
            "On scrap cloth folded lengthwise, mark a 1/2 shoulder line, armhole depth, and 1/4 bust + ease using chalk and L-scale.",
            "Draw the solid stitching line first, then offset the dashed cutting line cleanly outside it.",
        ),
        pro_tailor_tip="Always keep the bottom blade of your shears resting FLAT on the cutting table while cutting — lifting the cloth into the air makes the bottom layer shift!",
        common_mistake="Cutting notches 1 cm deep right through the stitching line — keep every notch a tiny 3–4 mm snip strictly inside the seam allowance.",
        diagram_svg=_SVG_SEAMS_EASE,
        practice_garment_code="straight_kurti",
        quiz=(
            QuizQuestion(
                id="l6_q1",
                question="On NAVIC cutting patterns, what do 1 notch vs. 2 notches on an armhole and sleeve cap signify?",
                options=("1 notch = Left, 2 notches = Right", "1 notch = Front armhole/sleeve, 2 notches = Back armhole/sleeve", "1 notch = Cotton, 2 notches = Silk", "Decorative marks"),
                correct_index=1,
                explanation="Standard international & Indian tailoring convention: single notch marks Front, double notch marks Back so sleeves are never sewn backwards.",
            ),
        ),
    ),
    Lesson(
        lesson_number=7,
        module="Module 2 · Core Skills",
        title="Necklines, Shaped Facings & 45° Bias Piping (Ureb Patti)",
        hindi_subtitle="Gala Banana, Bukram Patti aur Ureb Piping",
        estimated_minutes=30,
        difficulty="Beginner",
        summary="Master clean, crisp, flat-lying necklines (Round, V-neck, Boat, Square, Sweetheart) using fused shaped facings and 45° bias strips, including curve-clipping and understitching so the facing never rolls outward.",
        objectives=(
            "Cut true 45° bias strips and join strips diagonally so seams have zero lumpiness.",
            "Clip concave neckline curves cleanly every 1 cm up to (never through!) the stitching line.",
            "Understitch the seam allowance to the facing so necklines stay crisp all day.",
        ),
        materials_needed=("2 cotton neckline practice squares (10\" × 10\")", "Thin fusible buckram/interfacing", "Sharp small trimming scissors"),
        key_concepts=(
            ("Clipping Inner Curves", "Tiny snips into the seam allowance allow an inward curve to open smoothly without pulling/puckering when turned."),
            ("Understitching", "Stitching 2 mm onto the facing catching both seam allowances underneath — locks the facing inside invisibly!"),
            ("45° Bias Strip (Ureb Patti)", "1.5-inch diagonal strip ideal for curved saree blouse necklines and sleeveless armholes."),
        ),
        step_by_step_practice=(
            "Cut a round neckline on a cotton practice square and a matching 1.5-inch wide shaped facing fused with light interfacing.",
            "Stitch facing right-sides-together at 3/8 in; clip the curve every 1 cm stopping 2 mm before the stitches.",
            "Press facing + allowances away from the garment, understitch on the facing 2 mm from the seam, then fold inside and steam-press flat!",
        ),
        pro_tailor_tip="For a razor-sharp V-neck point, take ONE tiny horizontal stitch right at the bottom tip of the V instead of a sharp needle pivot — it turns cleanly with zero pucker!",
        common_mistake="Forgetting to clip curves before turning — an unclipped curve pulls tightly into ugly wrinkles around the collarbone.",
        diagram_svg=_SVG_SEAMS_EASE,
        practice_garment_code="saree_blouse",
        quiz=(
            QuizQuestion(
                id="l7_q1",
                question="What is the purpose of 'understitching' a neckline facing?",
                options=("To make the neckline tighter", "To keep the facing rolled cleanly inside so it never peeks out on the right side", "To add embroidery", "To replace shoulder seams"),
                correct_index=1,
                explanation="Understitching anchors the seam allowance to the facing side so the outer neckline rolls slightly inward and stays flat.",
            ),
        ),
    ),
    Lesson(
        lesson_number=8,
        module="Module 2 · Core Skills",
        title="Darts, Pleats & Gathers (Shaping Flat Cloth Around 3D Curves)",
        hindi_subtitle="Plates (Darts), Chunnatein aur Pleats",
        estimated_minutes=30,
        difficulty="Beginner",
        summary="Transform flat 2D fabric into sculpted 3D shape: sew vanishing-point blouse darts without pointy bubbles, fold uniform Punjabi salwar knife pleats, and run two-row gathering threads smoothly.",
        objectives=(
            "Stitch tapered blouse & waist darts from wide base to vanishing tip without backstitching the apex.",
            "Fold balanced left/right facing knife pleats for Simple & Patiala salwars.",
            "Press darts in the proper tailoring direction (vertical darts toward center; horizontal bust darts downward).",
        ),
        materials_needed=("Cotton practice swatches", "Tailor's chalk", "Glass-head pins", "Steam iron"),
        key_concepts=(
            ("Dart Apex Vanishing Point", "Taper the last 3 stitches directly along the folded cloth edge, leave 3-inch thread tails, and hand-tie a neat knot — NEVER backstitch at the apex!"),
            ("Knife Pleats (Salwar)", "Deep crisp folds all facing toward Center Front on the front half, giving fluid volume without hip bulk."),
            ("Two-Row Gathering", "Sew two parallel basting rows (stitch length 4.5 mm) 1/4 in apart and pull BOTH bobbin threads together for even gathers."),
        ),
        step_by_step_practice=(
            "Mark a 1-inch wide × 4.5-inch long dart on scrap cotton; fold along centerline, pin, stitch from base to tip tapering smoothly off the fold, and tie off tails.",
            "Press the dart flat first, then press toward the centerline over a rolled towel (tailor's ham substitute) to see the smooth 3D curve appear!",
            "Fold 6 even 1-inch pleats along an 18-inch strip, baste across the top at 3/8 in, and check symmetry.",
        ),
        pro_tailor_tip="Never backstitch the pointed tip of a blouse dart! Backstitching creates a hard lumpy 'dimple' right on the bust point.",
        common_mistake="Stopping the dart abruptly at a steep angle instead of tapering smoothly parallel to the fold for the final 1/2 inch.",
        diagram_svg=_SVG_FIT_DIAGNOSTIC,
        practice_garment_code="simple_salwar",
        quiz=(
            QuizQuestion(
                id="l8_q1",
                question="How should you secure the pointed apex tip of a blouse or waist dart?",
                options=("Backstitch heavily 5 times right on the tip", "Taper gently off the fold, leave thread tails, and hand-tie a small knot", "Cut right through the tip", "Leave zero tail"),
                correct_index=1,
                explanation="Tying off thread tails at the vanishing point produces a completely smooth, bubble-free bust contour.",
            ),
        ),
    ),
    Lesson(
        lesson_number=9,
        module="Module 2 · Core Skills",
        title="Setting In a Sleeve Smoothly (Zero Armhole Puckers)",
        hindi_subtitle="Baju Lagana (Armhole aur Sleeve Cap Ease)",
        estimated_minutes=35,
        difficulty="Beginner → Intermediate",
        summary="Demystify the skill beginners fear most: why a sleeve cap is always ~22 mm longer than the armhole, how to ease that fullness smoothly over the shoulder cap with two easing threads, and matching Front (1 notch) vs. Back (2 notches).",
        objectives=(
            "Explain why sleeve cap arc length exceeds total armhole circumference by 18–30 mm (cap ease).",
            "Pin a sleeve in exact Master Tailor order: Underarm → Shoulder Apex → Front/Back Notches → Ease top cap.",
            "Stitch a smooth pucker-free armhole seam with the sleeve facing UP toward you.",
        ),
        materials_needed=("Practice bodice armhole + matched NAVIC sleeve cut from scrap cotton", "Pins", "Steam iron"),
        key_concepts=(
            ("Sleeve Cap Ease", "Extra 18–30 mm curved fullness in the sleeve cap that wraps smoothly over the rounded top of your shoulder bone — NOT gathers!"),
            ("Front Armhole Scoop", "The front armhole is cut 12–19 mm deeper inward than the back so fabric never bunches when your arms reach forward."),
            ("Sleeve-Up Sewing", "Feed the armhole against the machine feed dogs (bottom) and hold the curved sleeve cap on top so you can watch for tiny tucks."),
        ),
        step_by_step_practice=(
            "Run two rows of long basting stitches (4.5 mm) over the upper sleeve cap between the front and back notches.",
            "Pull bobbin threads gently by ~1.5 cm until the sleeve cap curves into a natural cup shape with ZERO visible pleats.",
            "Pin Underarm seam first, Apex notch to Shoulder seam second, Front/Back notches third, then stitch smoothly at 1/2 in.",
        ),
        pro_tailor_tip="Steam-shrink the eased sleeve cap seam allowance over the tip of your ironing board BEFORE pinning into the armhole — it drops in like magic!",
        common_mistake="Sewing the Left sleeve into the Right armhole! Always match Single Notch (1) to Front and Double Notch (2) to Back before stitching.",
        diagram_svg=_SVG_FIT_DIAGNOSTIC,
        practice_garment_code="straight_kurti",
        quiz=(
            QuizQuestion(
                id="l9_q1",
                question="Why is a properly drafted set-in sleeve cap slightly longer (~22 mm) than the armhole opening?",
                options=("It is a drafting mistake", "To provide invisible 3D cap ease over the rounded shoulder bone so the sleeve hangs smoothly without pulling", "To form ruffled gathers", "To shrink after washing"),
                correct_index=1,
                explanation="Invisible cap ease molds flat fabric over the 3D curve of the deltoid muscle without creating tucks.",
            ),
        ),
    ),
    # ================= MODULE 3: FIRST COMPLETE GARMENTS (LESSONS 10–12) =================
    Lesson(
        lesson_number=10,
        module="Module 3 · First Garments",
        title="First Complete Garment: Simple Punjabi Salwar",
        hindi_subtitle="Pehla Poora Kapda: Sada Punjabi Salwar",
        estimated_minutes=45,
        difficulty="Beginner-Friendly",
        summary="Your first wearable full garment! Simple Punjabi Salwar uses straight geometric cuts (Belt, 2 Pallas, 4 Kalis, 2 Ponchas) with zero curved armholes — ideal for building total confidence from raw cloth to final ironed garment.",
        objectives=(
            "Generate your exact Simple Salwar cutting shapes, pleat count, and raw cloth layout in NAVIC Studio.",
            "Assemble Pallas + Kalis cleanly, join crotch seams, fold symmetrical waist pleats, and attach the Nefa drawstring belt.",
            "Construct stiffened, topstitched Poncha (mohri) ankle cuffs with crisp parallel quilting lines.",
        ),
        materials_needed=("2.5–3.25 m pre-washed cotton cloth (44\" wide)", "1 metre 1.5\" bukram/canvas strip for poncha", "Drawstring (nada)"),
        key_concepts=(
            ("Belt-and-Kali Architecture", "2 straight center pallas framed by 4 angled kalis create wide flowing drape while wasting almost zero cloth."),
            ("Nefa Drawstring Casing", "2-inch top fold on the waist belt with a cleanly finished 1-inch center slit for threading the drawstring."),
            ("Poncha Buckram", "Stiff cotton canvas/bukram sewn inside the bottom ankle cuff so the salwar drapes sharply above the shoes."),
        ),
        step_by_step_practice=(
            "Launch Simple Punjabi Salwar in NAVIC Cut & Stitch Studio and enter Waist, Hip, Salwar Length, Ankle, and Crotch Depth.",
            "Cut Belt on fold, 2 Pallas, 4 Kalis, and 2 Poncha strips following the Raw Cloth Cutting Layout.",
            "Follow Steps 1–5 in the Cut & Stitch Guide: Join Kalis to Pallas → Crotch → Pleats into Belt → Buckram Poncha → Continuous Inseam!",
        ),
        pro_tailor_tip="Always stitch the poncha cuffs FLAT BEFORE sewing the final inseam! Trying to quilt stiff buckram inside a closed narrow ankle tube is 10x harder.",
        common_mistake="Forgetting to check your calculated pleat count across the front half — unevenly distributed pleats make one leg pull twisted.",
        diagram_svg=_SVG_GRAINLINE,
        practice_garment_code="simple_salwar",
        quiz=(
            QuizQuestion(
                id="l10_q1",
                question="When should you attach and quilt the stiffened poncha (ankle cuff) on a Punjabi Salwar?",
                options=("After closing the leg inseams", "While the leg bottom is still open and FLAT before sewing the final inseam", "Before joining kalis to pallas", "Only by hand"),
                correct_index=1,
                explanation="Sewing buckram ponchas flat before closing the inseam produces razor-straight decorative stitch lines.",
            ),
        ),
    ),
    Lesson(
        lesson_number=11,
        module="Module 3 · First Garments",
        title="Second Complete Garment: Straight-Cut Kurti with Crisp Side Slits",
        hindi_subtitle="Seedha Kurti aur Safai se Chak (Side Slits) Banana",
        estimated_minutes=50,
        difficulty="Beginner-Friendly",
        summary="Draft and stitch a tailored Straight-Cut Kurti featuring deep-back shoulder balance, custom front/back necklines, scooped front armholes, matched set-in sleeves, 1.5-inch alteration margins, and razor-straight chak side slits.",
        objectives=(
            "Understand why Front armhole is scooped deeper than Back and why Back shoulder narrows slightly for deep back necks.",
            "Sew smooth side seams stopping precisely at the hip chak notch with strong backstitching.",
            "Press and stitch crisp, flat, non-twisting double-folded side slits (chak).",
        ),
        materials_needed=("2.50 m pre-washed cotton/rayon cloth (44\" wide)", "Matching thread", "Thin fusible interfacing for neck facings"),
        key_concepts=(
            ("Deep-Back Shoulder Rule", "Whenever back neck depth exceeds 5 inches, reducing 1/2 shoulder slightly prevents neckline straps from slipping off shoulders."),
            ("1.5-inch Side Margin", "Classic Indian boutique side seam margin allowing easy future loosening without remaking the kurti."),
            ("Chak (Side Slit) Reinforcement", "Always backstitch 3–4 times at the hip slit notch so slits never tear open when sitting."),
        ),
        step_by_step_practice=(
            "Launch Straight-Cut Kurti in NAVIC Cut & Stitch Studio and pick your neckline & sleeve length.",
            "Verify your raw cloth sufficiency (e.g., 2.50 m at 44\" cotton) and cut Front, Back, Sleeves, and Facings.",
            "Stitch in exact sequence: Neck Facings → Shoulders → Set Sleeves → Side Seams to Hip Notch → Pressed Side Slits & Hem!",
        ),
        pro_tailor_tip="Press your side slits completely flat with steam BEFORE sitting at the machine — fabric folded by hot steam glides straight under the presser foot with zero twisting.",
        common_mistake="Stopping the side seam 2 inches too low below the fullest hip, which makes the kurti pull horizontally across the seat when sitting.",
        diagram_svg=_SVG_SEAMS_EASE,
        practice_garment_code="straight_kurti",
        quiz=(
            QuizQuestion(
                id="l11_q1",
                question="Why does NAVIC automatically narrow the drafted shoulder width slightly when Back Neck Depth is deeper than 5 inches?",
                options=("To save fabric", "So the wider open back neckline never slips off the customer's shoulders", "To make sleeves shorter", "Only for boat necks"),
                correct_index=1,
                explanation="Deep back necks open up the upper back; slight shoulder reduction keeps the bodice anchored comfortably on the shoulders.",
            ),
        ),
    ),
    Lesson(
        lesson_number=12,
        module="Module 3 · First Garments",
        title="Tailored Bottoms: Palazzo & Indian Cigarette Pants",
        hindi_subtitle="Palazzo aur Cigarette Pant (Aasan Curve & Crease Grain)",
        estimated_minutes=45,
        difficulty="Intermediate",
        summary="Step up to structured trousers! Learn anatomical Front vs. Back crotch curves, why the Back waist sits 1.25 inches taller than the Front, why center-crease grainline discipline stops twisted legs, and how to sew a clean continuous crotch U-seam.",
        objectives=(
            "Explain why Front and Back trouser panels are NEVER identical (Back seat width + Back rise height lift).",
            "Align vertical center-crease grainlines equidistant from the selvedge before cutting.",
            "Execute the 'One-Leg-Inside-The-Other' continuous double-stitched crotch U-seam.",
        ),
        materials_needed=("2.45 m medium cotton/linen/rayon (44\" wide)", "1.5 in flat elastic + bukram for front waistband", "Measuring tape"),
        key_concepts=(
            ("Back Rise Lift (+1.25 in)", "Extra vertical height at Center Back waist so trousers never dip down in back when sitting."),
            ("Center-Crease Grainline", "Keeping the trouser center line strictly parallel to the selvedge prevents legs from spiraling around the ankles."),
            ("Continuous Crotch U-Seam", "Turn one finished trouser leg right-side-out, slide it inside the other leg, and stitch the entire front-to-back crotch U in one reinforced pass!"),
        ),
        step_by_step_practice=(
            "Launch Palazzo or Indian Cigarette Pants in NAVIC Studio and inspect the anatomical difference between Front Leg and Back Leg SVGs.",
            "Measure from the center grainline to the selvedge at both waist and hem before pinning.",
            "Sew Waist Darts (Cigarette) → Outseams → Inseams → Continuous Double-Stitched Crotch U-Seam → Waistband + Elastic Lock-Stitch!",
        ),
        pro_tailor_tip="Always stitch one straight line right through the middle of an elasticated waistband (stretching elastic flat as you sew) so the elastic NEVER twists inside the casing!",
        common_mistake="Cutting Front and Back trouser legs identically — identical panels always dig into the back seat and pull downward when seated.",
        diagram_svg=_SVG_FIT_DIAGNOSTIC,
        practice_garment_code="cigarette_pants",
        quiz=(
            QuizQuestion(
                id="l12_q1",
                question="Why is the Back trouser panel drafted ~1.25 inches taller at Center Back waist than the Front panel?",
                options=("Decoration", "To accommodate body curvature over the seat when bending and sitting so the back waist never slips down", "Because of hem folding", "Only for men's pants"),
                correct_index=1,
                explanation="Sitting increases the vertical distance from waist to chair over the seat; back rise lift keeps the waistband level and comfortable.",
            ),
        ),
    ),
    # ================= MODULE 4: PRECISION & MASTER FIT (LESSONS 13–14) =================
    Lesson(
        lesson_number=13,
        module="Module 4 · Precision & Fit",
        title="Precision Fitted Garment: 4-Dart & Princess-Cut Saree Blouse",
        hindi_subtitle="Saree Blouse: Bust Apex, 4-Plate aur Princess-Cut",
        estimated_minutes=55,
        difficulty="Intermediate",
        summary="Master the crown jewel of Indian ladies' tailoring: drafting around the exact bust-point apex, sewing crisp 4-dart or sculpted Princess-Cut curved seams, building clean hook-and-eye plackets, and bias-finishing deep back necks.",
        objectives=(
            "Locate exact Bust Apex drop and separation and verify symmetry on both front panels.",
            "Stitch either 4 balanced darts stopping 1 in from apex OR smooth Bézier Princess-Cut seams matched at the apex notch.",
            "Construct clean inward-folded Hook placket and extended Eye placket with zero gaping.",
        ),
        materials_needed=("1.10–1.30 m blouse fabric + matching cotton lining", "5 metal hooks & eyes", "Hand needle for turpai"),
        key_concepts=(
            ("Bust Apex Point", "The 3D focal center of blouse shaping — every dart points directly toward it, stopping 20–25 mm short so the fabric rounds softly."),
            ("Princess-Cut Seam", "Replaces separate waist and armhole darts with one continuous sculptural seam over the bust curve."),
            ("Hook vs. Eye Placket", "Hook strip folds cleanly inside on the right edge; Eye strip extends outward on the left edge so they overlap seamlessly."),
        ),
        step_by_step_practice=(
            "Draft a Classic 4-Dart Saree Blouse or Princess-Cut Saree Blouse in NAVIC Studio using accurate Full Bust, Upper Bust, and Waist.",
            "Always test-stitch your first tailored blouse on inexpensive cotton lining (toile) before cutting expensive brocade or Banarasi silk!",
            "Sew 2 extra parallel alteration lines 1/4 in apart inside the 1.5-inch side margin.",
        ),
        pro_tailor_tip="Angle your shoulder seam 3 mm downward toward the NECK edge on deep-back blouses — this tiny Master Tailor tilt locks blouse straps firmly onto sloping shoulders!",
        common_mistake="Measuring only Full Bust without Upper Bust — on fuller busts, using Full Bust for the upper chest/armhole makes the blouse gape loose at the neckline.",
        diagram_svg=_SVG_FIT_DIAGNOSTIC,
        practice_garment_code="princess_cut_blouse",
        quiz=(
            QuizQuestion(
                id="l13_q1",
                question="Why should blouse darts stop ~20–25 mm (about 1 inch) BEFORE reaching the exact Bust Point Apex?",
                options=("To save thread", "So the fabric curves softly and naturally over the bust instead of forming a sharp pointy cone", "So hooks fit", "Because darts only go on the back"),
                correct_index=1,
                explanation="Stopping darts 1 inch short of the apex distributes fullness smoothly over the natural bust contour.",
            ),
        ),
    ),
    Lesson(
        lesson_number=14,
        module="Module 4 · Precision & Fit",
        title="Fitting Diagnostics, Alterations & Final Master QC Inspection",
        hindi_subtitle="Fitting Sudharna aur Final Quality Check",
        estimated_minutes=35,
        difficulty="Intermediate",
        summary="Learn to read fabric wrinkles like a 30-year master tailor! Diagnose horizontal pull lines, vertical bagging, shoulder slipping, armhole tightness, and hem dipping — and run NAVIC's professional final QC checklist on every finished garment.",
        objectives=(
            "Read horizontal, vertical, and diagonal pull lines immediately during a customer fitting.",
            "Apply safe non-destructive alterations using built-in side margins and shoulder/dart adjustments.",
            "Execute a 5-point final Master Tailor quality audit before delivering or wearing any garment.",
        ),
        materials_needed=("Any garment you stitched", "Safety pins / straight pins", "Measuring tape", "Chalk"),
        key_concepts=(
            ("Horizontal Pull Lines", "Always mean TOO TIGHT across that circumference (bust, hip, bicep) → let out 1/4–1/2 in from the side margin."),
            ("Vertical Loose Folds", "Always mean TOO WIDE → pin smoothly along side seams or deepen waist darts symmetrically."),
            ("Diagonal Armhole Wrinkles", "Armhole too shallow/tight or sleeve cap too short → scoop armhole curve cleanly by 6–10 mm."),
            ("Toile Verification", "Before cutting precious silk/wedding fabric, sew a fast cotton test version (toile), record fit notes in NAVIC Customer Profile, then cut final cloth with 100% confidence!"),
        ),
        step_by_step_practice=(
            "Try on a stitched garment in front of a mirror; lift both arms and sit in a chair to test real movement ease.",
            "Check the 5 Master QC points: (1) Underarm & shoulder cross-seams aligned within 3 mm, (2) Flat non-gaping neckline, (3) Level hem 360°, (4) Clean pressed seam allowances, (5) Symmetrical left/right fit.",
            "Save any fitting adjustments as Fitting Notes on the customer's NAVIC profile so future garments come out perfect on the first cut!",
        ),
        pro_tailor_tip="Fabric never lies — wrinkles ALWAYS point like arrows straight toward the exact spot that is too tight or pulling!",
        common_mistake="Cutting away the 1.5-inch side margins before the customer tries on the garment — always keep alteration margins intact until final fit approval.",
        diagram_svg=_SVG_FIT_DIAGNOSTIC,
        practice_garment_code="anarkali_suit",
        quiz=(
            QuizQuestion(
                id="l14_q1",
                question="During a trial fitting, you see tight HORIZONTAL pull lines stretching across the hip of a kurti. What is the cause and fix?",
                options=("Too wide — take in more", "Too narrow/tight across the hip — let out the side seams using the built-in 1.5 in alteration margin", "Neckline too deep", "Hem too long"),
                correct_index=1,
                explanation="Horizontal drag lines always signal insufficient width/ease across that zone; letting out the side margin resolves the pull cleanly.",
            ),
            QuizQuestion(
                id="l14_q2",
                question="What should a tailor do before cutting expensive silk or bridal fabric on a brand-new pattern?",
                options=("Cut straight into the silk immediately", "Sew a quick test toile in inexpensive cotton, check fit, and record notes", "Skip seam allowances", "Skip pre-pressing"),
                correct_index=1,
                explanation="Testing a new block on inexpensive cotton protects expensive fabrics and guarantees bespoke fit.",
            ),
        ),
    ),
)

LESSON_BY_NUMBER: dict[int, Lesson] = {lesson.lesson_number: lesson for lesson in LESSONS}


def list_lessons_summary() -> list[dict]:
    """Return compact metadata for all 14 lessons for curriculum overview cards."""
    return [
        {
            "lesson_number": lesson.lesson_number,
            "module": lesson.module,
            "title": lesson.title,
            "hindi_subtitle": lesson.hindi_subtitle,
            "estimated_minutes": lesson.estimated_minutes,
            "difficulty": lesson.difficulty,
            "summary": lesson.summary,
            "practice_garment_code": lesson.practice_garment_code,
            "drill_count": len(lesson.step_by_step_practice),
            "quiz_count": len(lesson.quiz),
        }
        for lesson in LESSONS
    ]


def get_lesson(lesson_number: int) -> dict:
    lesson = LESSON_BY_NUMBER.get(lesson_number)
    if lesson is None:
        raise KeyError(f"Lesson {lesson_number} does not exist (valid: 1..{len(LESSONS)})")
    data = asdict(lesson)
    # Convert tuple of (term, desc) into clean objects for JSON APIs
    data["key_concepts"] = [{"term": t, "explanation": e} for t, e in lesson.key_concepts]
    # Omit correct_index from public lesson payload until submitted? Keeping explanations in grading response!
    data["quiz"] = [
        {"id": q.id, "question": q.question, "options": list(q.options)}
        for q in lesson.quiz
    ]
    return data


def grade_lesson_quiz(lesson_number: int, answers: dict[str, int]) -> dict:
    lesson = LESSON_BY_NUMBER.get(lesson_number)
    if lesson is None:
        raise KeyError(f"Lesson {lesson_number} does not exist")

    total = len(lesson.quiz)
    correct = 0
    results: list[dict] = []
    for q in lesson.quiz:
        chosen = answers.get(q.id)
        is_right = chosen == q.correct_index
        if is_right:
            correct += 1
        results.append(
            {
                "question_id": q.id,
                "chosen_index": chosen,
                "correct_index": q.correct_index,
                "is_correct": is_right,
                "explanation": q.explanation,
            }
        )
    score_pct = round((correct / total) * 100) if total else 100
    passed = score_pct >= 70 or (total == 1 and correct == 1)
    return {
        "lesson_number": lesson_number,
        "correct_count": correct,
        "total_questions": total,
        "score_pct": score_pct,
        "passed": passed,
        "results": results,
    }
