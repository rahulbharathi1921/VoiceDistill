"""Audio training modules including knowledge distillation."""

from .audio_trainer import AudioDistillationTrainer, AudioTrainingState
from .losses import AudioKnowledgeDistillationLoss, CTC_Loss, CrossEntropyLoss
from .optimizer import AudioOptimizerFactory, create_audio_optimizer

__all__ = [
    "AudioDistillationTrainer",
    "AudioTrainingState",
    "AudioKnowledgeDistillationLoss",
    "CTC_Loss",
    "CrossEntropyLoss",
    "AudioOptimizerFactory",
    "create_audio_optimizer",
]
