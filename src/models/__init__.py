"""Acoustic model definitions and registry."""

from .registry import AcousticModelRegistry, get_acoustic_model
from .acoustic_models import TeacherAcousticModel, StudentAcousticModel
from .transformer_models import TransformerAcousticModel, Wav2Vec2Model, HuBERTModel
from .distillation import AudioDistillationLayer, FeatureDistillation, LogitDistillation
from .multilingual import MultilingualModel, LanguageDetector

__all__ = [
    "AcousticModelRegistry",
    "get_acoustic_model",
    "TeacherAcousticModel",
    "StudentAcousticModel",
    "TransformerAcousticModel",
    "Wav2Vec2Model",
    "HuBERTModel",
    "AudioDistillationLayer",
    "FeatureDistillation",
    "LogitDistillation",
    "MultilingualModel",
    "LanguageDetector",
]
