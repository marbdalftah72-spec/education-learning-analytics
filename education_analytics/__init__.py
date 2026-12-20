"""Education Learning Analytics: progress, engagement, risk, and reporting."""
from .api import LearningAnalyticsAPI
from .config import Settings
from .errors import AnalyticsError, ValidationError, NotFoundError, DuplicateError
from .models import Learner, Course, Unit, Assessment, Enrollment, Submission, LearningEvent
from .seed import build_demo_repository
from .storage import Repository

__version__="1.0.0"
__all__=["LearningAnalyticsAPI","Settings","Repository","build_demo_repository",
         "Learner","Course","Unit","Assessment","Enrollment","Submission",
         "LearningEvent","AnalyticsError","ValidationError","NotFoundError",
         "DuplicateError","__version__"]
