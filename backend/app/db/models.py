"""Import all SQLAlchemy models here so Alembic autogenerate detects every table."""

from app.db.base import Base  # noqa: F401
from app.modules.auth.models import RefreshToken, User  # noqa: F401
from app.modules.users.models import ExpertProfile, FarmerProfile  # noqa: F401
from app.modules.crops.models import (  # noqa: F401
    Crop,
    CropRiskWindow,
    CropStage,
    CropTask,
    CropTemplate,
)
from app.modules.lifecycle.models import FarmerCrop, FarmerCropTask  # noqa: F401
from app.modules.markets.models import (  # noqa: F401
    Commodity,
    DataSyncLog,
    Market,
    MarketPrice,
    PriceAlert,
)
from app.modules.schemes.models import (  # noqa: F401
    GovernmentScheme,
    SchemeApplication,
    SchemeEligibilityRule,
)
from app.modules.knowledge.models import (  # noqa: F401
    ArticleCategory,
    ArticleTranslation,
    KnowledgeArticle,
)
from app.modules.questions.models import (  # noqa: F401
    ExpertAnswer,
    FarmerQuestion,
    QuestionComment,
)
from app.modules.notifications.models import Notification  # noqa: F401
from app.modules.admin.models import AuditLog  # noqa: F401
