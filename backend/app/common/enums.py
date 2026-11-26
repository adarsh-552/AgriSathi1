from enum import Enum


class UserRole(str, Enum):
    FARMER = "farmer"
    EXPERT = "expert"
    ADMIN = "admin"


class CropSeason(str, Enum):
    KHARIF = "kharif"
    RABI = "rabi"
    ZAID = "zaid"
    PERENNIAL = "perennial"


class FarmerCropStatus(str, Enum):
    ACTIVE = "active"
    HARVESTED = "harvested"
    ARCHIVED = "archived"


class TaskCategory(str, Enum):
    LAND_PREP = "land_prep"
    SOWING = "sowing"
    IRRIGATION = "irrigation"
    FERTILIZER = "fertilizer"
    PEST_CONTROL = "pest_control"
    WEEDING = "weeding"
    HARVEST = "harvest"


class TaskStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    SKIPPED = "skipped"


class RiskSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class SchemeScope(str, Enum):
    CENTRAL = "central"
    STATE = "state"


class ApplicationStatus(str, Enum):
    INTERESTED = "interested"
    APPLIED = "applied"
    APPROVED = "approved"
    REJECTED = "rejected"


class ArticleStatus(str, Enum):
    DRAFT = "draft"
    IN_REVIEW = "in_review"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class QuestionStatus(str, Enum):
    OPEN = "open"
    ANSWERED = "answered"
    RESOLVED = "resolved"


class NotificationType(str, Enum):
    CROP_TASK = "crop_task"
    PRICE_ALERT = "price_alert"
    EXPERT_ANSWER = "expert_answer"
    SCHEME_UPDATE = "scheme_update"
    SYSTEM = "system"
