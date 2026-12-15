"""Deterministic, rule-based specialty coffee recommendation engine (zero AI dependency).

Domain principles strictly enforced:
- Never treat 1:2 ratio or 25-30s shot time as an absolute universal truth.
- Never infer under- or over-extraction from time alone: logged taste always takes priority.
- Never fabricate extraction yield (EY%) without an actual TDS measurement.
- Always recommend changing ONE variable at a time while listing what to keep constant.
- Respect the user's recorded equipment capabilities (e.g. grinder unit, machine temperature options).
"""

from __future__ import annotations

from collections.abc import Sequence

from app.models.coffee import Coffee, CoffeeBag
from app.models.equipment import Grinder, Machine
from app.models.extraction import Extraction
from app.models.user import UserProfile
from app.schemas.dial_in import AdjustmentVariable, BaristaRecommendation
from app.services.calculations import (
    compute_avg_flow_rate,
    compute_brew_ratio,
    compute_days_since_roast,
)


def _fmt_ratio(ratio: float | None) -> str | None:
    if ratio is None or ratio <= 0:
        return None
    txt = f"{ratio:.1f}".rstrip("0").rstrip(".")
    return f"1:{txt}"


def _build_observed_summary(extraction: Extraction, coffee: Coffee | None, locale: str) -> str:
    parts: list[str] = []
    if coffee and coffee.name:
        parts.append(coffee.name)
    elif extraction.coffee_name_snapshot:
        parts.append(extraction.coffee_name_snapshot)

    params: list[str] = []
    if extraction.dose_g is not None and extraction.dose_g > 0:
        params.append(f"{extraction.dose_g:g} g")
    if extraction.yield_g is not None and extraction.yield_g > 0:
        params.append(f"→ {extraction.yield_g:g} g")
    ratio_txt = _fmt_ratio(
        extraction.brew_ratio or compute_brew_ratio(extraction.dose_g, extraction.yield_g)
    )
    if ratio_txt:
        params.append(f"({ratio_txt})")
    if extraction.duration_s is not None and extraction.duration_s > 0:
        params.append(f"{extraction.duration_s:g} s")
    if extraction.grind_setting:
        unit = f" {extraction.grinder_unit_snapshot}" if extraction.grinder_unit_snapshot else ""
        params.append(
            f"mouture {extraction.grind_setting}{unit}"
            if locale == "fr"
            else f"grind {extraction.grind_setting}{unit}"
        )

    if params:
        parts.append(" ".join(params))

    tasting = extraction.tasting
    if tasting:
        sensory: list[str] = []
        if tasting.overall_rating is not None:
            sensory.append(f"{tasting.overall_rating:g}/10")
        if tasting.acidity_quality == "unpleasant_sharp":
            sensory.append(
                "acidité désagréable/agressive" if locale == "fr" else "unpleasant sharp acidity"
            )
        elif tasting.acidity_quality == "pleasant_fruity":
            sensory.append(
                "acidité fruitée agréable" if locale == "fr" else "pleasant fruity acidity"
            )
        if tasting.bitterness_quality == "excessive_harsh":
            sensory.append("amertume excessive" if locale == "fr" else "excessive harsh bitterness")
        elif tasting.bitterness_quality == "pleasant_cocoa":
            sensory.append(
                "amertume cacao agréable" if locale == "fr" else "pleasant cocoa bitterness"
            )
        if tasting.mouthfeel == "watery":
            sensory.append("texture aqueuse" if locale == "fr" else "watery mouthfeel")
        elif tasting.mouthfeel == "astringent_dry":
            sensory.append(
                "sensation sèche/astringente" if locale == "fr" else "dry/astringent mouthfeel"
            )
        for label, score in (
            ("douceur" if locale == "fr" else "sweetness", tasting.sweetness),
            ("corps" if locale == "fr" else "body", tasting.body),
            ("intensité" if locale == "fr" else "intensity", tasting.intensity),
            ("longueur" if locale == "fr" else "finish", tasting.finish_length),
            ("équilibre" if locale == "fr" else "balance", tasting.balance),
        ):
            if score is not None and score <= 2:
                sensory.append(f"{label} {score}/5")
        if sensory:
            parts.append(" · ".join(sensory))

    if not parts:
        return (
            "Extraction enregistrée avec des données partielles."
            if locale == "fr"
            else "Extraction logged with partial data."
        )
    return " — ".join(parts)


ESPRESSO = {"espresso", "ristretto", "lungo"}
POUR_OVER = {"v60", "chemex"}
IMMERSION = {"french_press", "cold_brew", "aeropress"}


def _rating(e: Extraction | None) -> float | None:
    return e.tasting.overall_rating if e and e.tasting else None


def _defect(e: Extraction) -> str | None:
    t = e.tasting
    if not t:
        return None
    infer = t.overall_rating is None or t.overall_rating < 8
    sour = t.acidity_quality == "unpleasant_sharp" or (
        infer and not t.acidity_quality and (t.acidity or 0) >= 4
    )
    harsh = (
        t.bitterness_quality == "excessive_harsh"
        or (infer and not t.bitterness_quality and (t.bitterness or 0) >= 4)
        or t.mouthfeel == "astringent_dry"
        or (t.astringency or 0) >= 4
    )
    if sour and harsh:
        return "mixed"
    return "sour" if sour else "harsh" if harsh else None


def _flow(e: Extraction) -> float | None:
    return e.avg_flow_rate_g_s or compute_avg_flow_rate(e.yield_g, e.duration_s)


def _same_grinder(a: Extraction, b: Extraction) -> bool:
    # Similar model names or missing IDs cannot establish a shared scale.
    return bool(
        a.grinder_id
        and a.grinder_id == b.grinder_id
        and a.grinder_unit_snapshot == b.grinder_unit_snapshot
    )


def _single_change(e: Extraction, prev: Extraction) -> str | None:
    if (
        e.machine_id != prev.machine_id
        or e.grinder_id != prev.grinder_id
        or e.temperature_label != prev.temperature_label
        or e.preinfusion_s != prev.preinfusion_s
        or e.coffee_bag_id != prev.coffee_bag_id
        or e.dose_g != prev.dose_g
    ):
        return None
    if e.grind_setting != prev.grind_setting:
        if (
            _same_grinder(e, prev)
            and e.grind_setting
            and prev.grind_setting
            and e.yield_g == prev.yield_g
        ):
            return "grind"
    elif e.yield_g and prev.yield_g and abs(e.yield_g - prev.yield_g) >= 1:
        return "yield"
    return None


def _drift(e: Extraction, ref: Extraction | None, fr: bool) -> str | None:
    if (
        not ref
        or e.grinder_id != ref.grinder_id
        or (e.grinder_id and (not _same_grinder(e, ref) or e.grind_setting != ref.grind_setting))
        or (
            e.machine_id != ref.machine_id
            or not e.dose_g
            or not ref.dose_g
            or abs(e.dose_g - ref.dose_g) > 0.5
            or not e.yield_g
            or not ref.yield_g
            or abs(e.yield_g - ref.yield_g) > ref.yield_g * 0.08
        )
    ):
        return None
    changes = []
    if e.timer_convention == ref.timer_convention and e.preinfusion_s == ref.preinfusion_s:
        a, b = _flow(ref), _flow(e)
        if a and b and abs(b - a) >= a * 0.2 and e.method in ESPRESSO | POUR_OVER:
            changes.append(f"{a:g} → {b:g} g/s")
        if (
            ref.duration_s
            and e.duration_s
            and abs(e.duration_s - ref.duration_s) >= ref.duration_s * 0.2
        ):
            changes.append(f"{ref.duration_s:g} → {e.duration_s:g} s")
    before, now = _rating(ref), _rating(e)
    if before is not None and now is not None and abs(before - now) >= 1:
        changes.append(f"{before:g} → {now:g}/10")
    if not changes:
        return None
    title = "Recette de référence" if fr else "Reference recipe"
    if not ref.is_reference:
        title = "Meilleure tasse précédente" if fr else "Best previous cup"
    if e.grind_setting and _same_grinder(e, ref):
        title += (" · mouture " if fr else " · grind ") + e.grind_setting
    else:
        title += " · " + ("dose et poids proches" if fr else "similar dose and yield")
    return title + " · " + " · ".join(changes)


def _bag_note(
    e: Extraction,
    bag: CoffeeBag | None,
    machine: Machine | None,
    uneven_or_sour: bool,
    flat_or_faster: bool,
    fr: bool,
) -> str | None:
    if not bag or not e.extracted_at:
        return None
    day = e.extracted_at.date()
    roasted = compute_days_since_roast(bag.roast_date, day)
    opened = compute_days_since_roast(bag.opened_date, day)
    espresso = e.method in ESPRESSO
    if uneven_or_sour and roasted is not None and roasted < (5 if espresso else 3):
        note = (
            f"Torréfaction J+{roasted}. Le CO₂ peut gêner le mouillage. "
            if fr
            else f"Day {roasted} after roasting. CO₂ can hinder wetting. "
        )
        if espresso and machine and machine.has_preinfusion and not e.preinfusion_s:
            return note + (
                "Lors d’un essai séparé, testez la préinfusion seule."
                if fr
                else "Try pre-infusion on its own in a separate test."
            )
        return note + (
            "Si le défaut persiste, regoûtez après deux jours de repos."
            if fr
            else "If this persists, taste again after two days of rest."
        )
    if flat_or_faster:
        if opened is not None and opened >= 21:
            age = f"Paquet ouvert depuis {opened} jours" if fr else f"Bag open for {opened} days"
        elif roasted is not None and roasted >= 35:
            age = f"Torréfaction J+{roasted}" if fr else f"Day {roasted} after roasting"
        else:
            return None
        return age + (
            ". Le grain a peut-être perdu une partie de ses arômes."
            if fr
            else ". The beans may have lost some aroma."
        )
    return None


def _yield_target(
    e: Extraction, longer: bool, small: bool, midpoint: float | None = None
) -> str | None:
    y = e.yield_g
    if not y or y <= 0:
        return None
    if midpoint is not None:
        target = f"{midpoint:g}"
        center = midpoint
    else:
        amounts = (4, 6) if longer else (3, 5)
        if e.method not in ESPRESSO or y < 25:
            amounts = (y * 0.05, y * 0.10)
        scale = (0.5 if small else 1) * (1 if longer else -1)
        low, high = sorted(round(y + scale * n, 1) for n in amounts)
        target = f"{low:g}–{high:g}"
        center = (low + high) / 2
    ratio = _fmt_ratio(compute_brew_ratio(e.dose_g, center))
    return f"{y:g} → {target} g" + (f" (≈ {ratio})" if ratio else "")


def generate_barista_recommendation(
    extraction: Extraction,
    *,
    coffee: Coffee | None = None,
    machine: Machine | None = None,
    grinder: Grinder | None = None,
    profile: UserProfile | None = None,
    same_coffee_count: int = 1,
    locale: str = "fr",
    bag: CoffeeBag | None = None,
    previous_extractions: Sequence[Extraction] = (),
    reference_extraction: Extraction | None = None,
) -> BaristaRecommendation:
    """Use only the supplied brewing context. Prior attempts are newest first."""
    e = extraction
    fr = locale != "en"
    espresso = e.method in ESPRESSO
    steep = e.method in IMMERSION
    pour = e.method in POUR_OVER
    moka = e.method == "moka"
    observed = _build_observed_summary(e, coffee, "fr" if fr else "en")
    flow = _flow(e)
    if espresso and flow:
        observed += f" · {flow:g} g/s"
    ratio = e.brew_ratio or compute_brew_ratio(e.dose_g, e.yield_g)
    unit = e.grinder_unit_snapshot or (grinder.adjustment_unit if grinder else None)
    name = e.grinder_name_snapshot or (
        " ".join(filter(None, (grinder.brand, grinder.model))) if grinder else None
    )
    setting = " ".join(filter(None, (e.grind_setting, unit))) if e.grind_setting else ""
    grind = " · ".join(filter(None, (name, setting)))
    weight = "Poids en tasse" if fr else "Yield"
    missing = []
    if not e.dose_g or e.dose_g <= 0:
        missing.append("Dose (g)")
    if not e.yield_g or e.yield_g <= 0:
        missing.append(f"{weight} (g)")
    if not e.duration_s or e.duration_s <= 0:
        missing.append("Durée (s)" if fr else "Brew time (s)")
    if not e.grind_setting:
        missing.append("Réglage de mouture" if fr else "Grind setting")

    prev = previous_extractions[0] if previous_extractions else None
    before, rating = _rating(prev), _rating(e)
    defect = _defect(e)
    sour, harsh = defect == "sour", defect == "harsh"
    uneven = defect == "mixed" or (espresso and e.puck_prep_quality == "poor")
    t = e.tasting
    weak = bool(
        t
        and (
            t.mouthfeel == "watery" or any(x is not None and x <= 2 for x in (t.body, t.intensity))
        )
    )
    flat = bool(
        t and any(x is not None and x <= 2 for x in (t.sweetness, t.finish_length, t.balance))
    )
    low = rating is not None and rating < 7
    loved = rating is not None and rating >= 8 and not defect
    fast = espresso and flow is not None and flow >= 2.4
    slow = espresso and flow is not None and 0 < flow <= 0.8
    light = bool(coffee and coffee.roast_level in ("light", "light_medium"))
    dark = bool(coffee and coffee.roast_level in ("dark", "medium_dark"))
    adjustable = bool(machine and len(set(machine.temperature_options or [])) >= 2)
    process = (coffee.process or "") if coffee else ""
    gentle = any(word in process.lower() for word in ("natur", "anaerob", "anaérob", "honey"))
    long_ratio = bool(ratio and ((espresso and ratio >= 2.4) or (pour and ratio >= 17.5)))
    drift = _drift(e, reference_extraction, fr)
    notes = [drift] if drift else []
    improved = False

    def result(
        variable: AdjustmentVariable,
        why: str,
        action: str,
        expected: str,
        evaluate: str,
        target: str | None = None,
    ) -> BaristaRecommendation:
        constants = []
        if e.dose_g and e.dose_g > 0:
            constants.append(f"Dose ({e.dose_g:g} g)")
        if not variable.startswith("yield_") and e.yield_g and e.yield_g > 0:
            constants.append(f"{weight} ({e.yield_g:g} g)")
        if not variable.startswith("grind_") and grind:
            constants.append(("Mouture" if fr else "Grind") + f" ({grind})")
        if e.temperature_label and not variable.startswith("temperature_"):
            constants.append(("Température" if fr else "Temperature") + f" ({e.temperature_label})")
        if espresso and e.preinfusion_s is not None:
            constants.append(
                ("Préinfusion" if fr else "Pre-infusion") + f" ({e.preinfusion_s:g} s)"
            )
        if steep and e.duration_s and not variable.startswith("steep_"):
            constants.append(("Infusion" if fr else "Steep") + f" ({e.duration_s:g} s)")
        if not constants:
            constants.append("Même café" if fr else "Same coffee")
        confidence = (
            "low"
            if variable == "log_tasting" or len(missing) > 2
            else ("high" if len(missing) <= 1 and (prev or same_coffee_count >= 2) else "medium")
        )
        return BaristaRecommendation(
            confidence=confidence,
            variable_to_change=variable,
            observed=observed,
            why=why,
            action=action,
            keep_constant=constants,
            expected_result=expected,
            how_to_evaluate=evaluate,
            missing_info=missing,
            next_target=target,
            context_note=" ".join(notes) or None,
        )

    def ask_taste() -> BaristaRecommendation:
        missing.append("Ressenti en bouche" if fr else "Taste and texture")
        return result(
            "log_tasting",
            "La note et la durée ne disent pas quel goût corriger."
            if fr
            else "Rating and time alone cannot identify which flavor to correct.",
            "Goûtez à nouveau en laissant tiédir. Notez si la tasse paraît acide, amère, sèche ou trop légère."
            if fr
            else "Taste again as the cup cools. Record whether it feels sour, bitter, dry or thin.",
            "Un repère pour choisir le prochain réglage."
            if fr
            else "A cue for choosing the next adjustment.",
            "Quel goût domine encore après la gorgée ?"
            if fr
            else "Which flavor lingers after a sip?",
        )

    if not t or (rating is None and not defect and not weak and not flat):
        return ask_taste()
    if loved:
        if before is not None and not drift:
            notes.append(
                ("Essai précédent" if fr else "Previous cup") + f" · {before:g} → {rating:g}/10"
            )
        action = (
            "Reproduisez cette recette à l’identique." if fr else "Repeat this recipe unchanged."
        )
        if not e.is_reference:
            action += (
                " Marquez-la comme référence si elle se confirme."
                if fr
                else " If it holds up, mark it as your reference."
            )
        return result(
            "keep_recipe",
            "Votre note indique une tasse à votre goût."
            if fr
            else "Your rating shows this cup suits you.",
            action,
            "Retrouver les saveurs qui vous ont plu."
            if fr
            else "Reproduce the flavors you enjoyed.",
            "Comparez la douceur, la texture et la note à cette tasse."
            if fr
            else "Compare sweetness, texture and rating with this cup.",
        )

    faster = (
        any(
            other
            and flow
            and _flow(other)
            and e.timer_convention == other.timer_convention
            and e.preinfusion_s == other.preinfusion_s
            and flow >= _flow(other) * 1.2
            for other in (prev, reference_extraction)
        )
        if espresso or pour
        else False
    )
    age = _bag_note(e, bag, machine, uneven or sour, weak or flat or faster or fast, fr)
    if age:
        notes.append(age)
    elif drift and faster and espresso:
        notes.append(
            "Un dégazage plus avancé ou une répartition différente peuvent accélérer le débit."
            if fr
            else "Degassing or a change in distribution could explain the faster flow."
        )

    def technique() -> BaristaRecommendation:
        if espresso:
            action = (
                "Répartissez la mouture uniformément dans le panier avant un tassage droit."
                if fr
                else "Distribute the grounds evenly in the basket before tamping level."
            )
        elif pour:
            action = (
                "Régularisez le versement pour mouiller tout le lit de café dès le départ."
                if fr
                else "Use a steady pour to wet the entire coffee bed from the start."
            )
        elif steep:
            action = (
                "Au début de l’immersion, remuez doucement une fois pour mouiller toute la mouture."
                if fr
                else "At the start of the steep, stir gently once to wet all the grounds."
            )
        elif moka:
            action = (
                "Répartissez le café dans le filtre de la moka sans le tasser."
                if fr
                else "Level the grounds in the moka basket without pressing them down."
            )
        else:
            action = (
                "Mouillez toute la mouture uniformément." if fr else "Wet all the grounds evenly."
            )
        return result(
            "puck_prep",
            "Un mouillage irrégulier peut donner des saveurs discordantes."
            if fr
            else "Uneven wetting can produce conflicting flavors.",
            action,
            "Une finale plus nette et plus douce." if fr else "A cleaner, sweeter finish.",
            "Comparez l’acidité et la sécheresse en finale."
            if fr
            else "Compare acidity and dryness on the finish.",
        )

    if uneven:
        return technique()

    change = _single_change(e, prev) if prev else None
    previous_defect = _defect(prev) if prev else None
    if change and prev and {defect, previous_defect} == {"sour", "harsh"}:
        why = (
            "Le défaut s’est inversé entre acidité vive et amertume ou sécheresse. Le dernier ajustement a peut-être été trop loin."
            if fr
            else "The defect flipped between sourness and bitterness or dryness. The last adjustment may have overshot."
        )
        expected = (
            "Une tasse plus douce entre ces deux extrêmes."
            if fr
            else "A sweeter cup between the two extremes."
        )
        check = (
            "Comparez la finale aux deux essais précédents."
            if fr
            else "Compare the finish with both previous attempts."
        )
        if change == "grind":
            target = f"{prev.grind_setting} ↔ {setting}"
            if name:
                target = f"{name} · {target}"
            return result(
                "grind_between",
                why,
                f"Revenez à mi-chemin entre les deux réglages si le moulin le permet ({target})."
                if fr
                else f"Move halfway back between the two settings if the grinder allows it ({target}).",
                expected,
                check,
                target,
            )
        midpoint = (prev.yield_g + e.yield_g) / 2
        notes.append(("Poids précédent" if fr else "Previous yield") + f" · {prev.yield_g:g} g")
        return result(
            "yield_longer" if midpoint > e.yield_g else "yield_shorter",
            why,
            f"Visez {midpoint:g} g en tasse, à mi-chemin entre les deux essais."
            if fr
            else f"Aim for {midpoint:g} g in the cup, halfway between the two attempts.",
            expected,
            check,
            _yield_target(e, midpoint > e.yield_g, False, midpoint),
        )

    switch = False
    if (
        change
        and prev
        and defect
        and previous_defect == defect
        and before is not None
        and rating is not None
    ):
        improved = rating - before >= 0.5
        switch = rating <= before
        if change == "grind":
            delta = ("Mouture" if fr else "Grind") + f" {prev.grind_setting} → {e.grind_setting}"
        else:
            delta = ("En tasse" if fr else "Yield") + f" {prev.yield_g:g} → {e.yield_g:g} g"
        notes.append(f"{delta} · {before:g} → {rating:g}/10.")
        if improved:
            notes.append(
                "La note progresse. Réduisez le pas du prochain essai."
                if fr
                else "Your rating improved. Take a smaller step."
            )
        elif switch:
            notes.append(
                "Pas de gain. Isolez un autre paramètre."
                if fr
                else "No improvement. Try another variable."
            )

    def note_process() -> None:
        if gentle:
            notes.append(
                f"{process} · "
                + (
                    "La solubilité peut varier. Commencez par un petit pas."
                    if fr
                    else "Solubility can vary. Start with a small step."
                )
            )

    def adjust_yield(longer: bool) -> BaristaRecommendation:
        target = _yield_target(e, longer, improved or gentle)
        if not target:
            return ask_taste()
        note_process()
        if longer:
            action = "Allongez légèrement la recette" if fr else "Extend the brew slightly"
            why = (
                "Un peu plus d’eau à dose égale peut révéler davantage de douceur."
                if fr
                else "Using more water with the same dose may bring out sweetness."
            )
            expected = "Une acidité plus ronde." if fr else "Rounder acidity."
            check = (
                "La douceur progresse-t-elle sans diluer la tasse ?"
                if fr
                else "Does sweetness improve without thinning the cup?"
            )
        else:
            action = (
                "Réduisez légèrement la quantité en tasse"
                if fr
                else "Reduce the amount in the cup slightly"
            )
            if harsh:
                why = (
                    "La fin de l’extraction peut accentuer les sensations âpres."
                    if fr
                    else "The last part of the brew can add harsh flavors."
                )
                expected = "Une finale moins sèche." if fr else "A less drying finish."
                check = (
                    "L’amertume recule-t-elle sans faire ressortir d’acidité vive ?"
                    if fr
                    else "Does bitterness recede without a sour edge?"
                )
            else:
                why = (
                    "Une boisson plus concentrée permet de tester l’effet de la dilution."
                    if fr
                    else "A more concentrated brew can help test whether dilution is the issue."
                )
                expected = (
                    "Plus de corps et de longueur en bouche."
                    if fr
                    else "More body and a longer finish."
                )
                check = (
                    "Comparez la texture et l’intensité à la dernière tasse."
                    if fr
                    else "Compare texture and intensity with your last cup."
                )
        if steep or pour:
            action = (
                "Ajustez l’eau d’infusion pour viser ce poids en tasse"
                if fr
                else "Adjust the brew water to aim for this weight in the cup"
            )
        return result(
            "yield_longer" if longer else "yield_shorter",
            why,
            f"{action} ({target}).",
            expected,
            check,
            target,
        )

    def adjust_grind(finer: bool) -> BaristaRecommendation:
        large = ((fast and finer) or (slow and not finer)) and not improved and not gentle
        note_process()
        if unit and grinder and grinder.adjustment_type != "stepless":
            # Keep custom units unchanged. Only inflect familiar click labels.
            singular = {"clics": "clic", "clicks": "click"}.get(unit.lower(), unit)
            step = f"2–3 {unit}" if large else f"1 {singular}"
        elif large:
            step = "2–3 petits pas" if fr else "2–3 small increments"
        else:
            step = "un micro-ajustement" if fr else "one micro-step"
        direction = (
            ("plus fin" if finer else "plus grossier") if fr else ("finer" if finer else "coarser")
        )
        target = f"{step} {direction}"
        origin = f" ({grind})" if grind else ""
        action = (
            f"Partez du réglage actuel{origin} et essayez {target}."
            if fr
            else f"Grind {target} than your current setting{origin}."
        )
        if finer:
            why = (
                "Une mouture plus fine peut faire ressortir la douceur."
                if fr
                else "A finer grind may bring out more sweetness."
            )
            expected = (
                "Plus de douceur et de longueur." if fr else "More sweetness and a longer finish."
            )
            check = (
                "La tasse gagne-t-elle en douceur sans sécheresse ?"
                if fr
                else "Is the cup sweeter without a dry finish?"
            )
        else:
            why = (
                "Une mouture plus grossière peut atténuer l’âpreté."
                if fr
                else "A coarser grind may soften harsh flavors."
            )
            expected = (
                "Moins d’amertume et de sécheresse." if fr else "Less bitterness and dryness."
            )
            check = (
                "La finale est-elle plus douce sans acidité agressive ?"
                if fr
                else "Is the finish sweeter without sharp acidity?"
            )
        if large and finer:
            why = (
                f"À {flow:g} g/s, l’eau passe vite. Ralentir l’écoulement peut développer la douceur."
                if fr
                else f"Flow is fast at {flow:g} g/s. Slowing it may bring out more sweetness."
            )
        elif large:
            why = (
                f"À {flow:g} g/s, l’écoulement est lent. Réduire la résistance peut atténuer l’âpreté."
                if fr
                else f"Flow is slow at {flow:g} g/s. Reducing resistance may soften the harsh finish."
            )
        return result(
            "grind_finer" if finer else "grind_coarser", why, action, expected, check, target
        )

    def temperature(up: bool) -> BaristaRecommendation:
        target = (
            ("Un palier plus chaud" if up else "Un palier plus froid")
            if fr
            else ("One step hotter" if up else "One step cooler")
        )
        if e.temperature_label:
            target = f"{e.temperature_label} → {target}"
        if up:
            why = (
                "Une torréfaction claire peut gagner en douceur avec une eau plus chaude."
                if fr
                else "A light roast may taste sweeter with hotter water."
            )
        else:
            why = (
                "Une eau moins chaude peut adoucir les notes amères de cette torréfaction foncée."
                if fr
                else "Cooler water can soften the bitter notes of this darker roast."
            )
        return result(
            "temperature_up" if up else "temperature_down",
            why,
            f"Si ce palier est disponible, comparez les deux réglages ({target})."
            if fr
            else f"If available, compare the adjacent setting ({target}).",
            "Une finale plus douce." if fr else "A sweeter finish.",
            "Comparez la douceur et l’amertume à la même température de dégustation."
            if fr
            else "Compare sweetness and bitterness at the same drinking temperature.",
            target,
        )

    if steep:
        if weak and not defect:
            return adjust_yield(False)
        if not defect and not flat:
            return ask_taste()
        longer = not harsh
        target = "+10 %" if longer else "−10 %"
        if e.duration_s and e.duration_s > 0:
            divisor, symbol = (60, "min") if e.method == "cold_brew" else (1, "s")
            current = e.duration_s / divisor
            target = f"{current:g} → {round(current * (1.1 if longer else 0.9), 1):g} {symbol}"
        return result(
            "steep_longer" if longer else "steep_shorter",
            "En immersion, la durée de contact permet de moduler l’extraction."
            if fr
            else "In immersion brewing, contact time controls how much is extracted.",
            f"Modifiez la durée d’infusion ({target}) en gardant la même agitation."
            if fr
            else f"Change steep time ({target}) with the same amount of stirring.",
            ("Plus de douceur." if longer else "Moins d’âpreté.")
            if fr
            else ("More sweetness." if longer else "Less harshness."),
            "Comparez la douceur et la finale après filtration."
            if fr
            else "Compare sweetness and finish after filtering.",
            target,
        )

    if moka:
        if harsh or (switch and change == "grind"):
            return result(
                "puck_prep",
                "Une chauffe trop forte peut accentuer l’âpreté de la moka."
                if fr
                else "Too much heat can make moka coffee harsh.",
                "Réduisez la chauffe pour obtenir un filet régulier dans la moka."
                if fr
                else "Reduce heat for a steady stream in the moka pot.",
                "Moins d’amertume." if fr else "Less bitterness.",
                "Goûtez la finale à chaud puis à tiède."
                if fr
                else "Compare the finish as it cools.",
            )
        if sour or flat or weak:
            return technique()
        return ask_taste()

    if switch and change == "grind":
        if (sour and long_ratio) or not e.yield_g:
            return technique()
        return adjust_yield(sour)
    if switch and change == "yield":
        return technique() if (sour and slow) or (harsh and fast) else adjust_grind(sour)
    if improved and change == "yield" and prev:
        # Continue a successful yield change only when it fits the lingering defect.
        extended = e.yield_g > prev.yield_g
        if (sour and extended and not long_ratio) or (harsh and not extended):
            return adjust_yield(sour)
        return technique() if (sour and slow) or (harsh and fast) else adjust_grind(sour)
    if improved and change == "grind" and not ((slow and sour) or (fast and harsh)):
        return adjust_grind(sour)

    if harsh:
        if long_ratio:
            return adjust_yield(False)
        if dark and adjustable:
            return temperature(False)
        if fast:
            return technique()
        return adjust_grind(False)
    if sour:
        if fast:
            return adjust_grind(True)
        if light and adjustable and (not ratio or ratio >= (2.2 if espresso else 15)):
            return temperature(True)
        if slow and long_ratio:
            return technique()
        if (slow or light) and e.yield_g and not long_ratio:
            return adjust_yield(True)
        return adjust_grind(True)
    if fast and (flat or weak) and not long_ratio:
        return adjust_grind(True)
    if weak or (long_ratio and (flat or low)):
        return adjust_yield(False)
    if flat or low:
        if fast and faster:
            return adjust_grind(True)
        if flat and light and adjustable:
            return temperature(True)
        if drift or slow or (t.balance is not None and t.balance <= 2):
            return technique()
        if flat and e.yield_g:
            return adjust_yield(False)
        return ask_taste()
    if (
        espresso
        and profile
        and ratio
        and ratio < 2.2
        and any(
            item in ("citrus", "red_fruits", "tropical_fruits", "floral")
            for item in (profile.aroma_preferences or [])
        )
    ):
        return adjust_yield(True)
    if light and adjustable:
        return temperature(True)
    return ask_taste()
