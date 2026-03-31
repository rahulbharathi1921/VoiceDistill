"""AudioEdge: Real-time Speech Command Recognition with Knowledge Distillation."""

__version__ = "1.0.0"
__author__ = "AudioEdge Contributors"
__license__ = "MIT"

from .audio import *
from .models import *
from .training import *
from .inference import *
from .evaluation import *
from .utils import *

__all__ = [
    # Audio modules
    "AudioPreprocessor",
    "AudioFeatureExtractor",
    "AudioAugmentor",
    # Model modules
    "AcousticModelRegistry",
    "TeacherAcousticModel",
    "StudentAcousticModel",
    # Training modules
    "AudioDistillationTrainer",
    "AudioKnowledgeDistillationLoss",
    # Inference modules
    "RealTimeInference",
    "AudioStreamProcessor",
    "ModelQuantizer",
    # Evaluation modules
    "AudioModelEvaluator",
    "SpeechRecognitionMetrics",
    # Utility modules
    "AudioLogger",
    "AudioConfigLoader",
    "AudioSecurityValidator",
]
