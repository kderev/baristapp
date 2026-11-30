"""Deterministic, rule-based specialty coffee recommendation engine (zero AI dependency).

Domain principles strictly enforced:
- Never treat 1:2 ratio or 25-30s shot time as an absolute universal truth.
- Never infer under- or over-extraction from time alone: logged taste always takes priority.
- Never fabricate extraction yield (EY%) without an actual TDS measurement.
- Always recommend changing ONE variable at a time while listing what to keep constant.
- Respect the user's recorded equipment capabilities (e.g. grinder unit, machine temperature options).
"""

from __future__ import annotations

from app.models.coffee import Coffee
from app.models.equipment import Grinder, Machine
from app.models.extraction import Extraction
from app.models.user import UserProfile
from app.schemas.dial_in import BaristaRecommendation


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
    ratio_txt = _fmt_ratio(extraction.brew_ratio)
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
        if sensory:
            parts.append(" · ".join(sensory))

    if not parts:
        return (
            "Extraction enregistrée avec des données partielles."
            if locale == "fr"
            else "Extraction logged with partial data."
        )
    return " — ".join(parts)


def _grinder_step_hint(grinder: Grinder | None, direction: str, locale: str) -> str:
    unit = grinder.adjustment_unit if grinder and grinder.adjustment_unit else None
    grinder_name = grinder.display_label if grinder else None
    if locale == "en":
        adj = "slightly finer" if direction == "finer" else "slightly coarser"
        if grinder_name and unit:
            return f"Adjust {grinder_name} {adj} (by 1–2 {unit} or a small increment)."
        if grinder_name:
            return f"Adjust {grinder_name} {adj} by one small increment."
        return f"Test a {adj} grind setting."
    adj_fr = "légèrement plus fine" if direction == "finer" else "légèrement plus grossière"
    if grinder_name and unit:
        return f"Tester une mouture {adj_fr} sur le {grinder_name} (1 à 2 {unit} ou un petit incrément)."
    if grinder_name:
        return f"Tester une mouture {adj_fr} sur le {grinder_name} (un petit incrément)."
    return f"Tester une mouture {adj_fr}."


def generate_barista_recommendation(
    extraction: Extraction,
    *,
    coffee: Coffee | None = None,
    machine: Machine | None = None,
    grinder: Grinder | None = None,
    profile: UserProfile | None = None,
    same_coffee_count: int = 1,
    locale: str = "fr",
) -> BaristaRecommendation:
    """Analyze a real logged extraction and propose a single, transparent adjustment."""
    lang = "en" if locale == "en" else "fr"
    is_fr = lang == "fr"
    observed = _build_observed_summary(extraction, coffee, lang)

    missing: list[str] = []
    if extraction.dose_g is None or extraction.dose_g <= 0:
        missing.append("Dose (g)" if is_fr else "Dose (g)")
    if extraction.yield_g is None or extraction.yield_g <= 0:
        missing.append("Poids en tasse (g)" if is_fr else "Yield in cup (g)")
    if extraction.duration_s is None or extraction.duration_s <= 0:
        missing.append("Durée d'extraction (s)" if is_fr else "Brew duration (s)")
    if not extraction.grind_setting:
        missing.append("Réglage de mouture" if is_fr else "Grind setting")

    tasting = extraction.tasting
    has_tasting = tasting is not None and any(
        [
            tasting.overall_rating is not None,
            tasting.acidity is not None,
            tasting.acidity_quality is not None,
            tasting.bitterness is not None,
            tasting.bitterness_quality is not None,
            tasting.mouthfeel is not None,
            tasting.sweetness is not None,
            tasting.astringency is not None,
        ]
    )

    # 1. No tasting data yet: never guess solely from shot time or ratio!
    if not has_tasting:
        missing.append("Évaluation gustative" if is_fr else "Tasting evaluation")
        return BaristaRecommendation(
            confidence="low",
            variable_to_change="log_tasting",
            observed=observed,
            why=(
                "Les paramètres numériques seuls (temps ou ratio) ne suffisent pas à conclure si la tasse est équilibrée : le goût reste le critère décisif."
                if is_fr
                else "Numeric parameters alone (time or ratio) cannot determine if a cup is balanced: taste is always the decisive criterion."
            ),
            action=(
                "Ajoutez une évaluation gustative (note /10, perception de l'acidité, de l'amertume et de la texture) sur cette extraction avant de modifier un réglage."
                if is_fr
                else "Add a quick tasting evaluation (rating /10, acidity, bitterness, and mouthfeel) before changing any variable."
            ),
            keep_constant=[
                "Dose, poids en tasse et réglage de mouture"
                if is_fr
                else "Dose, yield, and grind setting"
            ],
            expected_result=(
                "Disposer d'un repère sensoriel fiable pour savoir dans quelle direction ajuster la prochaine tasse."
                if is_fr
                else "Establish a clear sensory baseline to guide your next single-variable adjustment."
            ),
            how_to_evaluate=(
                "Indiquez si l'acidité et l'amertume vous semblent agréables, équilibrées ou excessives."
                if is_fr
                else "Note whether acidity and bitterness feel pleasant, balanced, or distracting."
            ),
            missing_info=missing,
        )

    assert tasting is not None
    confidence = (
        "high"
        if len(missing) <= 1 and same_coffee_count >= 2
        else "medium"
        if len(missing) <= 2
        else "low"
    )

    sharp_acidity = tasting.acidity_quality == "unpleasant_sharp" or (
        tasting.acidity is not None
        and tasting.acidity >= 4
        and tasting.acidity_quality != "pleasant_fruity"
        and (tasting.overall_rating is None or tasting.overall_rating < 8.0)
    )
    harsh_bitterness = tasting.bitterness_quality == "excessive_harsh" or (
        tasting.bitterness is not None
        and tasting.bitterness >= 4
        and tasting.bitterness_quality != "pleasant_cocoa"
        and (tasting.overall_rating is None or tasting.overall_rating < 8.0)
    )
    astringent = tasting.mouthfeel == "astringent_dry" or (
        tasting.astringency is not None and tasting.astringency >= 4
    )
    watery = tasting.mouthfeel == "watery" or (
        tasting.body is not None and tasting.body <= 2 and not harsh_bitterness
    )
    high_satisfaction = (
        tasting.overall_rating is not None
        and tasting.overall_rating >= 8.0
        and not sharp_acidity
        and not harsh_bitterness
        and not astringent
    )

    roast_is_light = bool(coffee and coffee.roast_level in ("light", "light_medium"))
    is_filter = extraction.method in ("v60", "chemex", "aeropress", "french_press", "cold_brew")
    ratio = extraction.brew_ratio
    flow = extraction.avg_flow_rate_g_s

    # 2. High user satisfaction: honor taste first — do NOT "fix" a great shot!
    if high_satisfaction:
        return BaristaRecommendation(
            confidence=confidence,
            variable_to_change="keep_recipe",
            observed=observed,
            why=(
                "Votre évaluation indique une tasse très réussie selon vos goûts, quels que soient les chiffres théoriques."
                if is_fr
                else "Your tasting evaluation shows a cup you genuinely enjoyed — taste always overrides theoretical targets."
            ),
            action=(
                "Conservez cette recette stable et validez-la comme extraction de référence pour ce café afin de vérifier sa reproductibilité."
                if is_fr
                else "Keep this recipe steady and mark it as your reference extraction for this coffee to confirm repeatability."
            ),
            keep_constant=[
                "Dose" if is_fr else "Dose",
                "Poids en tasse" if is_fr else "Yield in cup",
                "Réglage de mouture" if is_fr else "Grind setting",
                (
                    "Technique de versement / agitation"
                    if is_filter
                    else "Préparation de la galette"
                )
                if is_fr
                else ("Pouring / agitation technique" if is_filter else "Puck preparation"),
            ],
            expected_result=(
                "Retrouver la même clarté, douceur et équilibre sur les prochaines tasses (avec ajustements mineurs éventuels à mesure que le grain dégaze)."
                if is_fr
                else "Reproduce the same clarity, sweetness, and balance consistently as the beans age."
            ),
            how_to_evaluate=(
                "Comparez votre prochaine tasse à celle-ci ; si l'écoulement accélère au fil des jours, resserrez très légèrement la mouture."
                if is_fr
                else "Compare your next shot against this reference; if flow speeds up over the week, tighten grind slightly."
            ),
            missing_info=missing,
        )

    # 3. Uneven extraction: puck prep (espresso) OR pour/bed uniformity (filter)
    if (not is_filter and extraction.puck_prep_quality == "poor") or (
        sharp_acidity and (harsh_bitterness or astringent)
    ):
        if is_filter:
            return BaristaRecommendation(
                confidence=confidence,
                variable_to_change="puck_prep",
                observed=observed,
                why=(
                    "La présence simultanée d'acidité agressive et d'amertume/astringence en méthode douce évoque souvent une extraction inégale du lit de café (zones sous-extraites et fines sur-extraites)."
                    if is_fr
                    else "Simultaneous sharp acidity and harsh bitterness/astringency in filter brewing often indicates uneven extraction across the coffee bed."
                ),
                action=(
                    "Stabilisez le versement (mouillage homogène pendant le bloom, débit doux et régulier pour garder un lit plat sans excès d'agitation) avant de changer la mouture."
                    if is_fr
                    else "Stabilize your pouring technique (even bloom saturation, steady gentle pour keeping a flat bed without excessive agitation) before changing grind setting."
                ),
                keep_constant=[
                    "Dose" if is_fr else "Dose",
                    "Volume d'eau total" if is_fr else "Total water weight",
                    "Réglage de mouture" if is_fr else "Grind setting",
                ],
                expected_result=(
                    "Une tasse plus nette et plus sucrée, avec moins d'astringence en finale."
                    if is_fr
                    else "A cleaner, sweeter cup with less dry astringency on the finish."
                ),
                how_to_evaluate=(
                    "Goûtez si l'acidité et la finale gagnent en propreté à paramètres identiques."
                    if is_fr
                    else "Taste whether clarity and finish improve while keeping all numeric parameters unchanged."
                ),
                missing_info=missing,
            )
        return BaristaRecommendation(
            confidence=confidence,
            variable_to_change="puck_prep",
            observed=observed,
            why=(
                "Une préparation de galette irrégulière ou la présence simultanée d'acidité agressive et d'amertume/astringence suggère un possible écoulement inégal (channeling), où certaines zones sont peu extraites et d'autres trop extraites."
                if is_fr
                else "An uneven puck or simultaneous sharp acidity and harsh bitterness/astringency often points to channeling, where water extracts parts of the bed unevenly."
            ),
            action=(
                "Améliorez l'homogénéité de la galette (distribution soignée / WDT et tassage bien droit) avant de changer la mouture ou le ratio."
                if is_fr
                else "Focus on even puck distribution (gentle WDT and level tamping) before changing grind setting or ratio."
            ),
            keep_constant=[
                "Dose" if is_fr else "Dose",
                "Poids en tasse" if is_fr else "Yield in cup",
                "Réglage de mouture" if is_fr else "Grind setting",
            ],
            expected_result=(
                "Un écoulement plus régulier et une diminution simultanée de l'acidité agressive et de la sécheresse en fin de bouche."
                if is_fr
                else "Steadier flow and a simultaneous reduction in both sharp sourness and dry astringency."
            ),
            how_to_evaluate=(
                "Observez si le goût devient plus propre et plus doux sans changer les autres variables."
                if is_fr
                else "Taste whether the finish feels cleaner and sweeter while keeping all numeric variables unchanged."
            ),
            missing_info=missing,
        )

    # 4. Unpleasant sharp acidity -> push extraction gently
    if sharp_acidity:
        should_extend_yield = (
            (roast_is_light and ratio is not None and ratio < 15.0)
            if is_filter
            else (
                (roast_is_light and ratio is not None and ratio < 2.2)
                or (flow is not None and flow < 1.0)
            )
        )
        if should_extend_yield:
            if is_filter and extraction.yield_g and extraction.yield_g > 0:
                step_g = max(15, round(extraction.yield_g * 0.08, -1))
                target_yield_hint = f" (ex. +{step_g:g} g d'eau)" if is_fr else f" (e.g. +{step_g:g} g water)"
            elif not is_filter and extraction.yield_g and extraction.yield_g > 0:
                target_yield_hint = f" (ex. vers {round(extraction.yield_g + 4, 0):g}–{round(extraction.yield_g + 6, 0):g} g)"
            else:
                target_yield_hint = ""
            return BaristaRecommendation(
                confidence=confidence,
                variable_to_change="yield_longer",
                observed=observed,
                why=(
                    "L'acidité agressive sur une torréfaction claire ou un ratio court peut s'équilibrer en augmentant légèrement le poids en tasse pour développer davantage de douceur."
                    if is_fr
                    else "Sharp acidity on a lighter roast or shorter ratio often softens when extending the beverage yield slightly to develop sweetness."
                ),
                action=(
                    f"Allongez légèrement le poids en tasse{target_yield_hint} tout en conservant exactement la même dose et la même mouture."
                    if is_fr
                    else f"Extend the yield in cup slightly{target_yield_hint} while keeping dose and grind setting unchanged."
                ),
                keep_constant=[
                    "Dose" if is_fr else "Dose",
                    "Réglage de mouture" if is_fr else "Grind setting",
                    "Température" if is_fr else "Temperature",
                ],
                expected_result=(
                    "Une acidité mieux intégrée, plus fruitée, et davantage de douceur."
                    if is_fr
                    else "More integrated, fruit-forward acidity and increased sweetness."
                ),
                how_to_evaluate=(
                    "Vérifiez si l'acidité devient agréable plutôt que piquante sans introduire d'amertume sèche."
                    if is_fr
                    else "Check whether acidity turns pleasant rather than sharp without introducing dry bitterness."
                ),
                missing_info=missing,
            )

        return BaristaRecommendation(
            confidence=confidence,
            variable_to_change="grind_finer",
            observed=observed,
            why=(
                "L'acidité désagréable observée laisse penser qu'une extraction légèrement plus poussée pourrait apporter plus de douceur et arrondir la tasse."
                if is_fr
                else "The unpleasant sharp acidity suggests a slightly more developed extraction may bring out more sweetness and balance."
            ),
            action=_grinder_step_hint(grinder, "finer", lang),
            keep_constant=[
                "Dose" if is_fr else "Dose",
                "Poids en tasse" if is_fr else "Yield in cup",
                ("Technique de versement" if is_filter else "Préparation de la galette")
                if is_fr
                else ("Pouring technique" if is_filter else "Puck preparation"),
            ],
            expected_result=(
                "Un écoulement un peu plus lent, une acidité moins agressive et une douceur plus présente."
                if is_fr
                else "Slightly slower flow, softer acidity, and more noticeable sweetness."
            ),
            how_to_evaluate=(
                "Goûtez si l'acidité devient plus ronde ; si une amertume sèche apparaît, vous êtes allé un cran trop fin."
                if is_fr
                else "Taste whether acidity softens; if dry bitterness appears, you went slightly too fine."
            ),
            missing_info=missing,
        )

    # 5. Excessive bitterness or astringency -> dial back extraction
    if harsh_bitterness or astringent:
        long_ratio_threshold = 17.5 if is_filter else 2.4
        if ratio is not None and ratio >= long_ratio_threshold:
            if is_filter and extraction.yield_g and extraction.yield_g > 60:
                delta_g = max(15, round(extraction.yield_g * 0.08, -1))
                target_yield_hint = (
                    f" (ex. vers {max(50, round(extraction.yield_g - delta_g, 0)):g} g)"
                )
            elif not is_filter and extraction.yield_g and extraction.yield_g > 15:
                target_yield_hint = f" (ex. vers {max(10, round(extraction.yield_g - 5, 0)):g} g)"
            else:
                target_yield_hint = ""
            return BaristaRecommendation(
                confidence=confidence,
                variable_to_change="yield_shorter",
                observed=observed,
                why=(
                    "Avec un ratio relativement allongé, l'amertume excessive ou l'astringence provient souvent des composés extraits en fin d'écoulement."
                    if is_fr
                    else "With a relatively long ratio, harsh bitterness or astringency often comes from compounds extracted late in the brew."
                ),
                action=(
                    (
                        f"Réduisez légèrement le volume d'eau{target_yield_hint} sans toucher au moulin."
                        if is_filter
                        else f"Arrêtez l'extraction un peu plus tôt pour réduire le poids en tasse{target_yield_hint}, sans toucher au moulin."
                    )
                    if is_fr
                    else (
                        f"Reduce total brew water slightly{target_yield_hint} without changing your grind setting."
                        if is_filter
                        else f"Stop the shot slightly earlier for a shorter yield{target_yield_hint}, without changing your grind setting."
                    )
                ),
                keep_constant=[
                    "Dose" if is_fr else "Dose",
                    "Réglage de mouture" if is_fr else "Grind setting",
                ],
                expected_result=(
                    "Moins d'amertume âcre, une finale plus propre et un corps plus rond."
                    if is_fr
                    else "Less harsh bitterness, cleaner finish, and fuller body."
                ),
                how_to_evaluate=(
                    "Observez la fin de bouche : elle doit rester douce plutôt que sèche."
                    if is_fr
                    else "Pay attention to the aftertaste: it should feel sweet rather than dry."
                ),
                missing_info=missing,
            )

        return BaristaRecommendation(
            confidence=confidence,
            variable_to_change="grind_coarser",
            observed=observed,
            why=(
                "L'amertume excessive ou la sensation astringente suggère de réduire légèrement l'extraction ou d'ouvrir un peu l'écoulement."
                if is_fr
                else "Excessive bitterness or astringency suggests easing extraction slightly or opening flow to avoid harshness."
            ),
            action=_grinder_step_hint(grinder, "coarser", lang),
            keep_constant=[
                "Dose" if is_fr else "Dose",
                "Poids en tasse" if is_fr else "Yield in cup",
                ("Technique de versement" if is_filter else "Préparation de la galette")
                if is_fr
                else ("Pouring technique" if is_filter else "Puck preparation"),
            ],
            expected_result=(
                "Une tasse plus douce, moins âcre et une finale moins sèche."
                if is_fr
                else "A sweeter, cleaner cup with noticeably less harshness and dryness."
            ),
            how_to_evaluate=(
                "Vérifiez si l'amertume recule sans rendre la tasse trop acide ou creuse."
                if is_fr
                else "Check whether bitterness recedes without making the cup sour or hollow."
            ),
            missing_info=missing,
        )

    # 6. Watery mouthfeel / light body -> tighten ratio slightly for richer texture
    if watery:
        return BaristaRecommendation(
            confidence=confidence,
            variable_to_change="yield_shorter",
            observed=observed,
            why=(
                "Une sensation aqueuse indique une boisson un peu trop diluée par rapport à la texture recherchée."
                if is_fr
                else "A watery mouthfeel indicates a cup that feels slightly too diluted for your preferred texture."
            ),
            action=(
                (
                    "Resserrez légèrement le ratio en réduisant le volume d'eau d'environ 5 à 10 %, tout en gardant dose et mouture stables."
                    if is_filter
                    else "Réduisez légèrement le poids en tasse de 3 à 5 g pour concentrer davantage la boisson, tout en gardant dose et mouture stables."
                )
                if is_fr
                else (
                    "Tighten your brew ratio by reducing total water by about 5–10% while keeping dose and grind setting fixed."
                    if is_filter
                    else "Reduce your yield in cup by 3–5 g to increase concentration while keeping dose and grind setting fixed."
                )
            ),
            keep_constant=[
                "Dose" if is_fr else "Dose",
                "Réglage de mouture" if is_fr else "Grind setting",
            ],
            expected_result=(
                "Plus de texture, un corps plus rond et une intensité aromatique accrue."
                if is_fr
                else "Richer texture, fuller body, and higher flavor intensity."
            ),
            how_to_evaluate=(
                "Évaluez le corps et vérifiez que l'acidité reste agréable."
                if is_fr
                else "Evaluate mouthfeel and ensure acidity remains pleasant."
            ),
            missing_info=missing,
        )

    # 7. Balanced / moderate cup: suggest an equipment-safe micro-experiment aligned with user taste preferences
    prefers_fruity = bool(
        profile
        and any(
            a in ("citrus", "red_fruits", "tropical_fruits", "floral")
            for a in (profile.aroma_preferences or [])
        )
    )
    has_temp_control = bool(
        machine and machine.temperature_options and len(machine.temperature_options) >= 2
    )

    if prefers_fruity and not is_filter and ratio is not None and ratio < 2.2:
        return BaristaRecommendation(
            confidence=confidence,
            variable_to_change="yield_longer",
            observed=observed,
            why=(
                "Votre tasse est déjà correcte sans défaut majeur. Pour mettre davantage en valeur les notes fruitées et d'agrumes que vous appréciez, un ratio légèrement plus ouvert mérite d'être comparé."
                if is_fr
                else "Your cup is already solid with no major flaw. To highlight the citrus and fruity clarity you enjoy, testing a slightly longer ratio is a worthwhile comparison."
            ),
            action=(
                "Testez un poids en tasse légèrement supérieur (+3 à +5 g) en conservant la dose et la mouture identiques."
                if is_fr
                else "Test a slightly higher yield (+3 to +5 g) while keeping dose and grind setting unchanged."
            ),
            keep_constant=[
                "Dose" if is_fr else "Dose",
                "Réglage de mouture" if is_fr else "Grind setting",
            ],
            expected_result=(
                "Une séparation aromatique plus nette sur les notes fruitées/florales."
                if is_fr
                else "Clearer separation of fruity and floral aromatics."
            ),
            how_to_evaluate=(
                "Comparez côte à côte avec votre essai précédent dans le journal pour choisir votre préférence."
                if is_fr
                else "Compare side-by-side with your previous shot in the journal and keep whichever tastes better."
            ),
            missing_info=missing,
        )

    if has_temp_control and roast_is_light:
        return BaristaRecommendation(
            confidence=confidence,
            variable_to_change="temperature_up",
            observed=observed,
            why=(
                "Votre machine propose plusieurs réglages de température et ce café est torréfié clair : un palier de température supérieur peut parfois accentuer la douceur."
                if is_fr
                else "Your machine offers temperature options and this coffee is lightly roasted: testing one step higher in temperature can sometimes boost sweetness."
            ),
            action=(
                "Testez un palier de température légèrement plus élevé sur votre machine en gardant exactement les mêmes paramètres."
                if is_fr
                else "Test one temperature step higher on your machine while keeping all other parameters fixed."
            ),
            keep_constant=[
                "Dose" if is_fr else "Dose",
                "Poids en tasse" if is_fr else "Yield in cup",
                "Réglage de mouture" if is_fr else "Grind setting",
            ],
            expected_result=(
                "Davantage de douceur et d'intensité aromatique sans changer l'écoulement."
                if is_fr
                else "Enhanced sweetness and aromatics without altering flow."
            ),
            how_to_evaluate=(
                "Notez si la tasse gagne en rondeur ou si une amertume indésirable apparaît."
                if is_fr
                else "Note whether the cup gains roundness or introduces unwanted bitterness."
            ),
            missing_info=missing,
        )

    return BaristaRecommendation(
        confidence=confidence,
        variable_to_change="grind_finer",
        observed=observed,
        why=(
            "La tasse est équilibrée mais peut encore gagner en intensité ou en douceur : un micro-ajustement de mouture permet d'explorer son potentiel."
            if is_fr
            else "The cup is balanced with room to explore sweetness and intensity: a tiny grind adjustment helps map its sweet spot."
        ),
        action=_grinder_step_hint(grinder, "finer", lang),
        keep_constant=[
            "Dose" if is_fr else "Dose",
            "Poids en tasse" if is_fr else "Yield in cup",
        ],
        expected_result=(
            "Observer si la douceur et la longueur en bouche augmentent ; sinon, revenir au réglage précédent."
            if is_fr
            else "See whether sweetness and finish length improve; if not, revert to your previous setting."
        ),
        how_to_evaluate=(
            "Comparez la note générale et l'équilibre avec l'extraction précédente."
            if is_fr
            else "Compare overall rating and balance directly against the previous shot."
        ),
        missing_info=missing,
    )
