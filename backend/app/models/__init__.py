"""Export all ORM models so Alembic and metadata discovery find them reliably."""

from app.models.ai import AIProviderConfig, CoachConversation, CoachMessage
from app.models.base import Base
from app.models.budget import BudgetExpense, BudgetHistory, BudgetSettings
from app.models.coffee import Coffee, CoffeeBag
from app.models.dial_in import DialInSession, DialInStep
from app.models.equipment import Accessory, Grinder, Machine
from app.models.extraction import (
    Extraction,
    ExtractionAccessory,
    TastingAroma,
    TastingEvaluation,
)
from app.models.integrations import NotificationPreference, SharedRecipeLink
from app.models.progression import (
    AcademyExerciseSession,
    AcademyLevelExam,
    AcademyProgress,
    AcademyUserSettings,
    MaintenanceLog,
    MaintenanceSchedule,
    Recipe,
)
from app.models.upload import UploadedFile
from app.models.user import User, UserProfile, UserSession, WebAuthnCredential

__all__ = [
    "AIProviderConfig",
    "AcademyExerciseSession",
    "AcademyLevelExam",
    "AcademyProgress",
    "AcademyUserSettings",
    "Accessory",
    "Base",
    "BudgetExpense",
    "BudgetHistory",
    "BudgetSettings",
    "CoachConversation",
    "CoachMessage",
    "Coffee",
    "CoffeeBag",
    "DialInSession",
    "DialInStep",
    "Extraction",
    "ExtractionAccessory",
    "Grinder",
    "Machine",
    "MaintenanceLog",
    "MaintenanceSchedule",
    "NotificationPreference",
    "Recipe",
    "SharedRecipeLink",
    "TastingAroma",
    "TastingEvaluation",
    "UploadedFile",
    "User",
    "UserProfile",
    "UserSession",
    "WebAuthnCredential",
]
