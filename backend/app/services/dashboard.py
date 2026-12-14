"""Dashboard Today service — strictly grounded in real persisted user records."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.coffee import Coffee, CoffeeBag
from app.models.equipment import Accessory, Grinder, Machine
from app.models.extraction import Extraction, TastingEvaluation
from app.models.user import UserProfile
from app.schemas.dashboard import (
    ActiveCoffeeSummary,
    DashboardTodayResponse,
    ProgressSummary,
)
from app.schemas.extraction import (
    ExtractionAccessoryResponse,
    ExtractionResponse,
    TastingAromaResponse,
    TastingEvaluationResponse,
)
from app.services.calculations import compute_days_since_roast


def serialize_extraction(extraction: Extraction) -> ExtractionResponse:
    tasting_resp: TastingEvaluationResponse | None = None
    if extraction.tasting is not None:
        tasting_resp = TastingEvaluationResponse(
            id=extraction.tasting.id,
            extraction_id=extraction.tasting.extraction_id,
            overall_rating=extraction.tasting.overall_rating,
            acidity=extraction.tasting.acidity,
            acidity_quality=extraction.tasting.acidity_quality,
            bitterness=extraction.tasting.bitterness,
            bitterness_quality=extraction.tasting.bitterness_quality,
            sweetness=extraction.tasting.sweetness,
            body=extraction.tasting.body,
            mouthfeel=extraction.tasting.mouthfeel,
            astringency=extraction.tasting.astringency,
            balance=extraction.tasting.balance,
            finish_length=extraction.tasting.finish_length,
            intensity=extraction.tasting.intensity,
            tasting_notes=extraction.tasting.tasting_notes,
            aromas=[
                TastingAromaResponse(
                    id=a.id,
                    category=a.category,
                    descriptor=a.descriptor,
                    intensity=a.intensity,
                )
                for a in extraction.tasting.aromas
            ],
        )

    return ExtractionResponse(
        id=extraction.id,
        extracted_at=extraction.extracted_at,
        coffee_id=extraction.coffee_id,
        coffee_bag_id=extraction.coffee_bag_id,
        machine_id=extraction.machine_id,
        grinder_id=extraction.grinder_id,
        coffee_name_snapshot=extraction.coffee_name_snapshot,
        machine_name_snapshot=extraction.machine_name_snapshot,
        grinder_name_snapshot=extraction.grinder_name_snapshot,
        grinder_unit_snapshot=extraction.grinder_unit_snapshot,
        method=extraction.method,
        grind_setting=extraction.grind_setting,
        dose_g=extraction.dose_g,
        yield_g=extraction.yield_g,
        duration_s=extraction.duration_s,
        timer_convention=extraction.timer_convention,
        preinfusion_s=extraction.preinfusion_s,
        temperature_label=extraction.temperature_label,
        pressure_bar=extraction.pressure_bar,
        basket_type=extraction.basket_type,
        water_type=extraction.water_type,
        puck_prep_quality=extraction.puck_prep_quality,
        notes=extraction.notes,
        photo_id=extraction.photo_id,
        is_favorite=extraction.is_favorite,
        is_reference=extraction.is_reference,
        brew_ratio=extraction.brew_ratio,
        avg_flow_rate_g_s=extraction.avg_flow_rate_g_s,
        estimated_cost=extraction.estimated_cost,
        estimated_cost_currency=extraction.estimated_cost_currency,
        drink_type=extraction.drink_type,
        extra_ingredients_cost=extraction.extra_ingredients_cost,
        consumables_cost=extraction.consumables_cost,
        direct_cost=extraction.direct_cost,
        full_cost=extraction.full_cost,
        academy_exercise_id=extraction.academy_exercise_id,
        accessories=[
            ExtractionAccessoryResponse(
                accessory_id=link.accessory_id,
                accessory_name_snapshot=link.accessory_name_snapshot,
            )
            for link in extraction.accessory_links
        ],
        tasting=tasting_resp,
        created_at=extraction.created_at,
        updated_at=extraction.updated_at,
    )


def _extraction_options():
    return (
        selectinload(Extraction.accessory_links),
        selectinload(Extraction.tasting).selectinload(TastingEvaluation.aromas),
    )


def build_today_dashboard(db: Session, user_id: str) -> DashboardTodayResponse:
    profile = db.get(UserProfile, user_id)

    has_equipment = any(
        db.scalar(
            select(func.count())
            .select_from(model)
            .where(model.user_id == user_id, model.is_archived.is_(False))
        )
        for model in (Machine, Grinder, Accessory)
    )
    total_coffees = int(
        db.scalar(select(func.count()).select_from(Coffee).where(Coffee.user_id == user_id)) or 0
    )
    total_extractions = int(
        db.scalar(select(func.count()).select_from(Extraction).where(Extraction.user_id == user_id))
        or 0
    )

    seven_days_ago = datetime.now(UTC) - timedelta(days=7)
    extractions_last_7 = int(
        db.scalar(
            select(func.count())
            .select_from(Extraction)
            .where(Extraction.user_id == user_id, Extraction.extracted_at >= seven_days_ago)
        )
        or 0
    )

    avg_rating_overall_raw = db.scalar(
        select(func.avg(TastingEvaluation.overall_rating))
        .join(Extraction, TastingEvaluation.extraction_id == Extraction.id)
        .where(Extraction.user_id == user_id, TastingEvaluation.overall_rating.is_not(None))
    )
    avg_rating_7_raw = db.scalar(
        select(func.avg(TastingEvaluation.overall_rating))
        .join(Extraction, TastingEvaluation.extraction_id == Extraction.id)
        .where(
            Extraction.user_id == user_id,
            Extraction.extracted_at >= seven_days_ago,
            TastingEvaluation.overall_rating.is_not(None),
        )
    )

    recent_rows = list(
        db.scalars(
            select(Extraction)
            .options(*_extraction_options())
            .where(Extraction.user_id == user_id)
            .order_by(Extraction.extracted_at.desc())
            .limit(5)
        )
    )
    last_extraction = recent_rows[0] if recent_rows else None

    # Determine active coffee: priority to status == "active", else coffee of last extraction, else most recent in_stock
    active_coffee_obj: Coffee | None = db.scalar(
        select(Coffee)
        .options(selectinload(Coffee.bags))
        .where(Coffee.user_id == user_id, Coffee.status == "active")
        .order_by(Coffee.updated_at.desc())
        .limit(1)
    )
    if active_coffee_obj is None and last_extraction is not None and last_extraction.coffee_id:
        active_coffee_obj = db.scalar(
            select(Coffee)
            .options(selectinload(Coffee.bags))
            .where(Coffee.user_id == user_id, Coffee.id == last_extraction.coffee_id)
        )
    if active_coffee_obj is None:
        active_coffee_obj = db.scalar(
            select(Coffee)
            .options(selectinload(Coffee.bags))
            .where(Coffee.user_id == user_id, Coffee.status == "in_stock")
            .order_by(Coffee.updated_at.desc())
            .limit(1)
        )

    active_coffee_summary: ActiveCoffeeSummary | None = None
    best_for_active: Extraction | None = None
    ref_for_active: Extraction | None = None

    if active_coffee_obj is not None:
        active_bag: CoffeeBag | None = next(
            (b for b in active_coffee_obj.bags if b.status == "active"),
            next((b for b in active_coffee_obj.bags if b.status == "unopened"), None),
        )
        coffee_extraction_count = int(
            db.scalar(
                select(func.count())
                .select_from(Extraction)
                .where(Extraction.user_id == user_id, Extraction.coffee_id == active_coffee_obj.id)
            )
            or 0
        )

        # Estimate remaining shots ONLY if we have a real average dose from this user's extractions
        avg_dose_raw = db.scalar(
            select(func.avg(Extraction.dose_g)).where(
                Extraction.user_id == user_id,
                Extraction.coffee_id == active_coffee_obj.id,
                Extraction.dose_g.is_not(None),
                Extraction.dose_g > 0,
            )
        )
        est_shots: int | None = None
        if (
            active_bag is not None
            and active_bag.remaining_weight_g is not None
            and avg_dose_raw is not None
            and avg_dose_raw > 0
        ):
            est_shots = int(active_bag.remaining_weight_g // float(avg_dose_raw))

        bag_price: float | None = None
        bag_currency: str | None = None
        price_per_kg: float | None = None
        est_cup_cost: float | None = None
        if active_bag is not None and active_bag.price is not None and active_bag.price >= 0:
            bag_price = round(float(active_bag.price), 2)
            bag_currency = active_bag.currency or "EUR"
            if active_bag.initial_weight_g and active_bag.initial_weight_g > 0:
                price_per_kg = round(
                    (float(active_bag.price) / float(active_bag.initial_weight_g)) * 1000.0, 2
                )
                if avg_dose_raw is not None and avg_dose_raw > 0:
                    est_cup_cost = round(
                        (float(avg_dose_raw) / float(active_bag.initial_weight_g))
                        * float(active_bag.price),
                        2,
                    )

        active_coffee_summary = ActiveCoffeeSummary(
            coffee_id=active_coffee_obj.id,
            name=active_coffee_obj.name,
            roaster=active_coffee_obj.roaster,
            origin_country=active_coffee_obj.origin_country,
            photo_id=active_coffee_obj.photo_id,
            active_bag_id=active_bag.id if active_bag else None,
            roast_date=active_bag.roast_date if active_bag else None,
            days_since_roast=compute_days_since_roast(active_bag.roast_date)
            if active_bag
            else None,
            initial_weight_g=active_bag.initial_weight_g if active_bag else None,
            remaining_weight_g=active_bag.remaining_weight_g if active_bag else None,
            estimated_remaining_shots=est_shots,
            extraction_count=coffee_extraction_count,
            bag_price=bag_price,
            bag_currency=bag_currency,
            price_per_kg=price_per_kg,
            estimated_cup_cost=est_cup_cost,
        )

        best_for_active = db.scalar(
            select(Extraction)
            .options(*_extraction_options())
            .join(TastingEvaluation, TastingEvaluation.extraction_id == Extraction.id)
            .where(
                Extraction.user_id == user_id,
                Extraction.coffee_id == active_coffee_obj.id,
                TastingEvaluation.overall_rating.is_not(None),
            )
            .order_by(TastingEvaluation.overall_rating.desc(), Extraction.extracted_at.desc())
            .limit(1)
        )
        ref_for_active = db.scalar(
            select(Extraction)
            .options(*_extraction_options())
            .where(
                Extraction.user_id == user_id,
                Extraction.coffee_id == active_coffee_obj.id,
                Extraction.is_reference.is_(True),
            )
            .order_by(Extraction.extracted_at.desc())
            .limit(1)
        )

    # Factual context note ONLY derived from real logged data (never invented on empty state)
    factual_note_key: str | None = None
    factual_note_params: dict[str, str | int | float] = {}
    if last_extraction is not None:
        if (
            last_extraction.tasting
            and last_extraction.tasting.acidity_quality == "unpleasant_sharp"
        ):
            factual_note_key = "last_shot_sharp_acidity"
        elif (
            last_extraction.tasting
            and last_extraction.tasting.bitterness_quality == "excessive_harsh"
        ):
            factual_note_key = "last_shot_harsh_bitterness"
        elif last_extraction.tasting and last_extraction.tasting.overall_rating is not None:
            factual_note_key = "last_shot_rated"
            factual_note_params["rating"] = round(last_extraction.tasting.overall_rating, 1)
        else:
            factual_note_key = "last_shot_unrated"

    # Deterministic barista recommendation ONLY when a real extraction exists (never invented!)
    today_recommendation = None
    if last_extraction is not None:
        from app.services.barista_rules import generate_barista_recommendation

        ext_coffee = (
            db.scalar(
                select(Coffee).where(
                    Coffee.id == last_extraction.coffee_id, Coffee.user_id == user_id
                )
            )
            if last_extraction.coffee_id
            else None
        )
        ext_machine = (
            db.scalar(
                select(Machine).where(
                    Machine.id == last_extraction.machine_id, Machine.user_id == user_id
                )
            )
            if last_extraction.machine_id
            else None
        )
        ext_grinder = (
            db.scalar(
                select(Grinder).where(
                    Grinder.id == last_extraction.grinder_id, Grinder.user_id == user_id
                )
            )
            if last_extraction.grinder_id
            else None
        )
        same_count = 1
        if last_extraction.coffee_id:
            same_count = int(
                db.scalar(
                    select(func.count())
                    .select_from(Extraction)
                    .where(
                        Extraction.user_id == user_id,
                        Extraction.coffee_id == last_extraction.coffee_id,
                    )
                )
                or 1
            )
        today_recommendation = generate_barista_recommendation(
            last_extraction,
            coffee=ext_coffee,
            machine=ext_machine,
            grinder=ext_grinder,
            profile=profile,
            same_coffee_count=same_count,
            locale=profile.locale if profile else "fr",
        )

    from app.models.dial_in import DialInSession
    from app.schemas.dashboard import (
        AcademyDashboardSummary,
        BudgetDashboardSummary,
        PassportDashboardSummary,
    )
    from app.services.academy_service import build_academy_overview
    from app.services.budget import build_budget_dashboard
    from app.services.passport import build_passport_overview

    active_dial_in_id = db.scalar(
        select(DialInSession.id)
        .where(DialInSession.user_id == user_id, DialInSession.status == "active")
        .order_by(DialInSession.updated_at.desc())
        .limit(1)
    )

    locale = "en" if (profile and profile.locale == "en") else "fr"

    budget_data = build_budget_dashboard(db, user_id, period="month", locale=locale)
    budget_summary = BudgetDashboardSummary(
        currency=budget_data["currency"],
        month_spend=budget_data["kpis"]["month_spend"],
        monthly_budget=budget_data["kpis"]["monthly_budget"],
        monthly_remaining=budget_data["kpis"]["monthly_remaining"],
        avg_cup_cost=budget_data["kpis"]["avg_direct_cup_cost"],
        all_time_savings=budget_data["cafe_comparison"]["all_time_savings"],
    )

    passport_data = build_passport_overview(db, user_id, locale=locale)
    latest_disc = passport_data.get("latest_discovery")
    passport_summary = PassportDashboardSummary(
        discovered_count=passport_data["discovered_count"],
        total_countries=passport_data["total_countries"],
        global_progress_pct=passport_data["global_progress_pct"],
        latest_country_code=latest_disc["code"] if latest_disc else None,
        latest_country_name=latest_disc["country_name"] if latest_disc else None,
        latest_country_flag=latest_disc["flag"] if latest_disc else None,
        latest_discovered_at=latest_disc["discovered_at"] if latest_disc else None,
    )

    academy_data = build_academy_overview(db, user_id, locale=locale)
    next_lesson = academy_data.get("next_recommended_lesson")
    academy_summary = AcademyDashboardSummary(
        completed_lessons=academy_data["completed_lessons"],
        total_lessons=academy_data["total_lessons"],
        total_xp=academy_data["rank"]["total_xp"],
        rank_title=academy_data["rank"]["title"],
        due_reviews_count=len(academy_data.get("due_reviews", [])),
        next_lesson_slug=next_lesson["slug"] if next_lesson else None,
        next_lesson_title=next_lesson["title"] if next_lesson else None,
        next_lesson_level=next_lesson["level"] if next_lesson else None,
    )

    return DashboardTodayResponse(
        display_name=profile.display_name if profile else None,
        onboarding_completed=profile.onboarding_completed if profile else False,
        has_equipment=has_equipment,
        has_coffees=total_coffees > 0,
        has_extractions=total_extractions > 0,
        active_coffee=active_coffee_summary,
        last_extraction=serialize_extraction(last_extraction) if last_extraction else None,
        best_extraction_for_active_coffee=serialize_extraction(best_for_active)
        if best_for_active
        else None,
        reference_extraction_for_active_coffee=serialize_extraction(ref_for_active)
        if ref_for_active
        else None,
        recent_extractions=[serialize_extraction(e) for e in recent_rows],
        progress=ProgressSummary(
            total_extractions=total_extractions,
            extractions_last_7_days=extractions_last_7,
            total_coffees=total_coffees,
            avg_rating_last_7_days=round(float(avg_rating_7_raw), 1)
            if avg_rating_7_raw is not None
            else None,
            avg_rating_overall=round(float(avg_rating_overall_raw), 1)
            if avg_rating_overall_raw is not None
            else None,
        ),
        factual_note_key=factual_note_key,
        factual_note_params=factual_note_params,
        today_recommendation=today_recommendation,
        active_dial_in_session_id=active_dial_in_id,
        budget_summary=budget_summary,
        passport_summary=passport_summary,
        academy_summary=academy_summary,
    )
