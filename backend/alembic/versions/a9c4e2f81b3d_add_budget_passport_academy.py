"""add_budget_passport_academy

Revision ID: a9c4e2f81b3d
Revises: 8b7c7c28a213
Create Date: 2026-12-01 18:10:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "a9c4e2f81b3d"
down_revision: str | None = "8b7c7c28a213"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # 1. Non-destructive column additions on existing tables
    with op.batch_alter_table("coffees", schema=None) as batch_op:
        batch_op.add_column(sa.Column("roaster_country", sa.String(length=120), nullable=True))

    with op.batch_alter_table("machines", schema=None) as batch_op:
        batch_op.add_column(sa.Column("purchase_price", sa.Float(), nullable=True))
        batch_op.add_column(
            sa.Column(
                "purchase_currency", sa.String(length=8), nullable=False, server_default="EUR"
            )
        )
        batch_op.add_column(sa.Column("amortization_shots", sa.Integer(), nullable=True))

    with op.batch_alter_table("grinders", schema=None) as batch_op:
        batch_op.add_column(sa.Column("purchase_price", sa.Float(), nullable=True))
        batch_op.add_column(
            sa.Column(
                "purchase_currency", sa.String(length=8), nullable=False, server_default="EUR"
            )
        )
        batch_op.add_column(sa.Column("amortization_shots", sa.Integer(), nullable=True))

    with op.batch_alter_table("accessories", schema=None) as batch_op:
        batch_op.add_column(sa.Column("purchase_date", sa.Date(), nullable=True))
        batch_op.add_column(sa.Column("purchase_price", sa.Float(), nullable=True))
        batch_op.add_column(
            sa.Column(
                "purchase_currency", sa.String(length=8), nullable=False, server_default="EUR"
            )
        )
        batch_op.add_column(sa.Column("amortization_shots", sa.Integer(), nullable=True))

    with op.batch_alter_table("extractions", schema=None) as batch_op:
        batch_op.add_column(sa.Column("drink_type", sa.String(length=48), nullable=True))
        batch_op.add_column(sa.Column("extra_ingredients_cost", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("consumables_cost", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("direct_cost", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("full_cost", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("academy_exercise_id", sa.String(length=120), nullable=True))
        batch_op.create_index(
            batch_op.f("ix_extractions_academy_exercise_id"),
            ["academy_exercise_id"],
            unique=False,
        )

    with op.batch_alter_table("academy_progress", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("xp_earned", sa.Integer(), nullable=False, server_default="0")
        )
        batch_op.add_column(
            sa.Column("attempts_count", sa.Integer(), nullable=False, server_default="0")
        )
        batch_op.add_column(sa.Column("best_score_pct", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("next_review_at", sa.DateTime(timezone=True), nullable=True))
        batch_op.add_column(
            sa.Column("review_interval_days", sa.Integer(), nullable=False, server_default="1")
        )
        batch_op.add_column(
            sa.Column("ease_factor", sa.Float(), nullable=False, server_default="2.5")
        )
        batch_op.add_column(sa.Column("weak_concepts", sa.JSON(), nullable=False, server_default="[]"))
        batch_op.add_column(
            sa.Column("last_reviewed_at", sa.DateTime(timezone=True), nullable=True)
        )

    # 2. Coffee Budget tables
    op.create_table(
        "budget_expenses",
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("category", sa.String(length=48), nullable=False),
        sa.Column("price", sa.Float(), nullable=False),
        sa.Column("currency", sa.String(length=8), nullable=False),
        sa.Column("quantity", sa.Float(), nullable=False),
        sa.Column("unit", sa.String(length=32), nullable=True),
        sa.Column("purchase_date", sa.Date(), nullable=False),
        sa.Column("vendor", sa.String(length=160), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("receipt_photo_id", sa.String(length=36), nullable=True),
        sa.Column("coffee_bag_id", sa.String(length=36), nullable=True),
        sa.Column("machine_id", sa.String(length=36), nullable=True),
        sa.Column("grinder_id", sa.String(length=36), nullable=True),
        sa.Column("accessory_id", sa.String(length=36), nullable=True),
        sa.Column("amortization_shots", sa.Integer(), nullable=True),
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["accessory_id"], ["accessories.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["coffee_bag_id"], ["coffee_bags.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["grinder_id"], ["grinders.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["machine_id"], ["machines.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("budget_expenses", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_budget_expenses_user_id"), ["user_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_budget_expenses_category"), ["category"], unique=False)
        batch_op.create_index(
            batch_op.f("ix_budget_expenses_purchase_date"), ["purchase_date"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_budget_expenses_coffee_bag_id"), ["coffee_bag_id"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_budget_expenses_machine_id"), ["machine_id"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_budget_expenses_grinder_id"), ["grinder_id"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_budget_expenses_accessory_id"), ["accessory_id"], unique=False
        )

    op.create_table(
        "budget_settings",
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("currency", sa.String(length=8), nullable=False),
        sa.Column("monthly_budget", sa.Float(), nullable=True),
        sa.Column("annual_budget", sa.Float(), nullable=True),
        sa.Column("savings_goal", sa.Float(), nullable=True),
        sa.Column("savings_goal_label", sa.String(length=160), nullable=True),
        sa.Column("include_amortization_default", sa.Boolean(), nullable=False),
        sa.Column("default_machine_amortization_shots", sa.Integer(), nullable=False),
        sa.Column("default_grinder_amortization_shots", sa.Integer(), nullable=False),
        sa.Column("default_milk_cost", sa.Float(), nullable=False),
        sa.Column("default_consumable_cost", sa.Float(), nullable=False),
        sa.Column("cafe_prices", sa.JSON(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
    )

    op.create_table(
        "budget_history",
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("period_type", sa.String(length=16), nullable=False),
        sa.Column("period_key", sa.String(length=16), nullable=False),
        sa.Column("budget_amount", sa.Float(), nullable=False),
        sa.Column("currency", sa.String(length=8), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "user_id", "period_type", "period_key", name="uq_budget_history_user_period"
        ),
    )
    with op.batch_alter_table("budget_history", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_budget_history_user_id"), ["user_id"], unique=False)

    # 3. Coffee Academy v2 tables
    op.create_table(
        "academy_level_exams",
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("level_number", sa.Integer(), nullable=False),
        sa.Column("score", sa.Integer(), nullable=False),
        sa.Column("total", sa.Integer(), nullable=False),
        sa.Column("passed", sa.Boolean(), nullable=False),
        sa.Column("xp_earned", sa.Integer(), nullable=False),
        sa.Column("certificate_code", sa.String(length=48), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "level_number", name="uq_academy_user_level"),
    )
    with op.batch_alter_table("academy_level_exams", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_academy_level_exams_user_id"), ["user_id"], unique=False
        )

    op.create_table(
        "academy_exercise_sessions",
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("exercise_id", sa.String(length=120), nullable=False),
        sa.Column("lesson_slug", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("target_extractions", sa.Integer(), nullable=False),
        sa.Column("linked_extraction_ids", sa.JSON(), nullable=False),
        sa.Column("user_reflection", sa.Text(), nullable=True),
        sa.Column("analysis_summary", sa.JSON(), nullable=True),
        sa.Column("xp_earned", sa.Integer(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("academy_exercise_sessions", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_academy_exercise_sessions_user_id"), ["user_id"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_academy_exercise_sessions_exercise_id"), ["exercise_id"], unique=False
        )

    op.create_table(
        "academy_user_settings",
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("weekly_goal_lessons", sa.Integer(), nullable=True),
        sa.Column("total_xp", sa.Integer(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
    )


def downgrade() -> None:
    op.drop_table("academy_user_settings")

    with op.batch_alter_table("academy_exercise_sessions", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_academy_exercise_sessions_exercise_id"))
        batch_op.drop_index(batch_op.f("ix_academy_exercise_sessions_user_id"))
    op.drop_table("academy_exercise_sessions")

    with op.batch_alter_table("academy_level_exams", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_academy_level_exams_user_id"))
    op.drop_table("academy_level_exams")

    with op.batch_alter_table("budget_history", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_budget_history_user_id"))
    op.drop_table("budget_history")

    op.drop_table("budget_settings")

    with op.batch_alter_table("budget_expenses", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_budget_expenses_accessory_id"))
        batch_op.drop_index(batch_op.f("ix_budget_expenses_grinder_id"))
        batch_op.drop_index(batch_op.f("ix_budget_expenses_machine_id"))
        batch_op.drop_index(batch_op.f("ix_budget_expenses_coffee_bag_id"))
        batch_op.drop_index(batch_op.f("ix_budget_expenses_purchase_date"))
        batch_op.drop_index(batch_op.f("ix_budget_expenses_category"))
        batch_op.drop_index(batch_op.f("ix_budget_expenses_user_id"))
    op.drop_table("budget_expenses")

    with op.batch_alter_table("academy_progress", schema=None) as batch_op:
        batch_op.drop_column("last_reviewed_at")
        batch_op.drop_column("weak_concepts")
        batch_op.drop_column("ease_factor")
        batch_op.drop_column("review_interval_days")
        batch_op.drop_column("next_review_at")
        batch_op.drop_column("best_score_pct")
        batch_op.drop_column("attempts_count")
        batch_op.drop_column("xp_earned")

    with op.batch_alter_table("extractions", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_extractions_academy_exercise_id"))
        batch_op.drop_column("academy_exercise_id")
        batch_op.drop_column("full_cost")
        batch_op.drop_column("direct_cost")
        batch_op.drop_column("consumables_cost")
        batch_op.drop_column("extra_ingredients_cost")
        batch_op.drop_column("drink_type")

    with op.batch_alter_table("accessories", schema=None) as batch_op:
        batch_op.drop_column("amortization_shots")
        batch_op.drop_column("purchase_currency")
        batch_op.drop_column("purchase_price")
        batch_op.drop_column("purchase_date")

    with op.batch_alter_table("grinders", schema=None) as batch_op:
        batch_op.drop_column("amortization_shots")
        batch_op.drop_column("purchase_currency")
        batch_op.drop_column("purchase_price")

    with op.batch_alter_table("machines", schema=None) as batch_op:
        batch_op.drop_column("amortization_shots")
        batch_op.drop_column("purchase_currency")
        batch_op.drop_column("purchase_price")

    with op.batch_alter_table("coffees", schema=None) as batch_op:
        batch_op.drop_column("roaster_country")
