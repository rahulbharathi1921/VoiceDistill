# Changelog

All notable changes to VoiceDistill will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial release of VoiceDistill
- Knowledge distillation framework for speech command recognition
- Real-time audio inference with streaming support
- Multiple audio preprocessing backends (torchaudio, librosa, soundfile)
- Audio augmentation pipeline (noise, time stretch, pitch shift)
- Privacy-focused design with local-only processing
- Model quantization support (int8, int4) for edge deployment
- Wake word detection capabilities
- Multi-language support framework
- Security validation for audio inputs and model checkpoints
- ONNX and TFLite export support
- Comprehensive configuration system with YAML support
- Experiment tracking integration (MLflow, TensorBoard)

### Security
- Audio input validation and sanitization
- Model checksum verification
- Secure path validation to prevent directory traversal
- Privacy mode with no external connections
- Environment variable support for sensitive configuration

## [1.0.0] - 2024-01-01

### Added
- Initial release

[Unreleased]: https://github.com/yourusername/VoiceDistill/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/yourusername/VoiceDistill/releases/tag/v1.0.0
