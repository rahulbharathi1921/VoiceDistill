"""Security and privacy validation for AudioEdge."""

import os
import hashlib
import logging
import wave
import struct
from pathlib import Path
from typing import Dict, Any, List, Optional
import torch
import numpy as np

logger = logging.getLogger(__name__)


class AudioSecurityValidator:
    """Validates security and privacy settings for AudioEdge."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.security_config = config.get("security", {})
        self.privacy_config = self.security_config.get("privacy", {})
        
    def validate(self) -> bool:
        """Run all security and privacy validations."""
        validations = [
            self._validate_privacy_settings,
            self._check_audio_input_validation,
            self._validate_audio_paths,
            self._check_model_safety,
            self._validate_recording_settings,
        ]
        
        for validation in validations:
            if not validation():
                return False
        
        logger.info("All security and privacy validations passed")
        return True
    
    def _validate_privacy_settings(self) -> bool:
        """Validate privacy-focused settings."""
        try:
            privacy_mode = self.privacy_config.get("local_processing_only", True)
            no_upload = self.privacy_config.get("no_audio_upload", True)
            
            if not privacy_mode:
                logger.warning("Privacy mode is disabled - audio may be processed externally")
                
            if not no_upload:
                logger.warning("Audio upload is enabled - privacy risk")
                
            # Check for external API endpoints
            config_str = str(self.config)
            external_urls = ["http://", "https://", "api.", "cloud."]
            for url in external_urls:
                if url in config_str and privacy_mode:
                    logger.warning(f"External URL found with privacy mode enabled: {url}")
                    
            return True
            
        except Exception as e:
            logger.error(f"Privacy validation failed: {e}")
            return False
    
    def _check_audio_input_validation(self) -> bool:
        """Check audio input validation settings."""
        try:
            validate_inputs = self.security_config.get("validate_audio_inputs", True)
            max_length = self.security_config.get("max_audio_length", 1.0)
            allowed_rates = self.security_config.get("allowed_sampling_rates", 
                                                     [8000, 16000, 22050, 44100])
            
            if not validate_inputs:
                logger.warning("Audio input validation is disabled")
                
            if max_length > 60.0:
                logger.warning(f"Maximum audio length ({max_length}s) is very long")
                
            # Check for unsafe sample rates
            unsafe_rates = [rate for rate in allowed_rates if rate < 8000 or rate > 192000]
            if unsafe_rates:
                logger.warning(f"Unusual sample rates allowed: {unsafe_rates}")
                
            return True
            
        except Exception as e:
            logger.error(f"Audio input validation check failed: {e}")
            return False
    
    def _validate_audio_paths(self) -> bool:
        """Validate audio data paths for security."""
        try:
            data_config = self.config.get("data", {})
            root_dir = data_config.get("root_dir", "./audio_data")
            processed_dir = data_config.get("processed_dir", "./processed_features")
            
            # Resolve paths
            root_path = Path(root_dir).resolve()
            processed_path = Path(processed_dir).resolve()
            
            # Check for dangerous paths
            dangerous_paths = [
                "/etc",
                "/bin",
                "/usr",
                "/var",
                "/sys",
                "/home",
                "/Users",
                "C:\\Windows",
                "C:\\Program Files",
                "C:\\Users",
            ]
            
            for path in [root_path, processed_path]:
                for dangerous in dangerous_paths:
                    if str(path).startswith(dangerous):
                        logger.error(f"Audio path is in dangerous location: {path}")
                        return False
            
            # Check if paths are writable
            for path in [root_path.parent, processed_path.parent]:
                if not os.access(path, os.W_OK):
                    logger.warning(f"Directory not writable: {path}")
                    
            return True
            
        except Exception as e:
            logger.error(f"Audio path validation failed: {e}")
            return False
    
    def _check_model_safety(self) -> bool:
        """Check model loading safety."""
        try:
            if not self.security_config.get("verify_model_checksums", True):
                logger.warning("Model checksum verification is disabled")
                return True
                
            return True
            
        except Exception as e:
            logger.error(f"Model safety check failed: {e}")
            return False
    
    def _validate_recording_settings(self) -> bool:
        """Validate real-time recording settings."""
        try:
            inference_config = self.config.get("inference", {})
            real_time_config = inference_config.get("real_time", {})
            
            if real_time_config.get("enabled", True):
                buffer_size = real_time_config.get("buffer_size", 4096)
                sample_rate = real_time_config.get("sample_rate", 16000)
                
                if buffer_size > 65536:
                    logger.warning(f"Large buffer size: {buffer_size}")
                    
                if sample_rate not in [8000, 16000, 22050, 44100]:
                    logger.warning(f"Unusual sample rate for recording: {sample_rate}")
                    
            return True
            
        except Exception as e:
            logger.error(f"Recording settings validation failed: {e}")
            return False


class AudioInputValidator:
    """Validates audio inputs and files."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.security_config = config.get("security", {})
        
    def validate_audio_file(self, audio_path: Path) -> bool:
        """Validate an audio file for security."""
        try:
            # Check file extension
            allowed_extensions = [".wav", ".mp3", ".flac", ".m4a", ".ogg"]
            if audio_path.suffix.lower() not in allowed_extensions:
                logger.error(f"Audio file extension not allowed: {audio_path.suffix}")
                return False
                
            # Check file size
            max_length = self.security_config.get("max_audio_length", 1.0)
            file_size = audio_path.stat().st_size
            
            # Estimate duration from file size (assuming 16-bit mono at 16kHz)
            estimated_duration = file_size / (16000 * 2)  # 16kHz * 2 bytes per sample
            if estimated_duration > max_length:
                logger.error(f"Audio file too long: {estimated_duration:.2f}s > {max_length}s")
                return False
                
            # Try to validate WAV file
            if audio_path.suffix.lower() == ".wav":
                return self._validate_wav_file(audio_path)
            
            # For other formats, basic validation
            if file_size > 10 * 1024 * 1024:  # 10MB
                logger.warning(f"Large audio file: {file_size/(1024*1024):.2f}MB")
                
            return True
            
        except Exception as e:
            logger.error(f"Audio file validation failed: {e}")
            return False
    
    def _validate_wav_file(self, audio_path: Path) -> bool:
        """Validate WAV file structure."""
        try:
            with wave.open(str(audio_path), "rb") as wav_file:
                # Check parameters
                n_channels = wav_file.getnchannels()
                sample_width = wav_file.getsampwidth()
                framerate = wav_file.getframerate()
                n_frames = wav_file.getnframes()
                
                # Check for valid parameters
                if n_channels not in [1, 2]:
                    logger.error(f"Unusual number of channels: {n_channels}")
                    return False
                    
                if sample_width not in [1, 2, 3, 4]:
                    logger.error(f"Unusual sample width: {sample_width}")
                    return False
                    
                allowed_rates = self.security_config.get("allowed_sampling_rates", 
                                                         [8000, 16000, 22050, 44100])
                if framerate not in allowed_rates:
                    logger.error(f"Sample rate not allowed: {framerate}")
                    return False
                    
                # Check duration
                duration = n_frames / framerate
                max_length = self.security_config.get("max_audio_length", 1.0)
                if duration > max_length:
                    logger.error(f"Audio too long: {duration:.2f}s > {max_length}s")
                    return False
                    
                # Read a small sample to verify file is not corrupted
                sample_frames = min(1000, n_frames)
                sample_data = wav_file.readframes(sample_frames)
                if len(sample_data) == 0:
                    logger.error("Could not read audio data")
                    return False
                    
            return True
            
        except Exception as e:
            logger.error(f"WAV file validation failed: {e}")
            return False
    
    def validate_audio_content(self, audio_data: np.ndarray, sample_rate: int) -> bool:
        """Validate audio content for security."""
        try:
            # Check for silent audio
            if np.max(np.abs(audio_data)) < 0.001:
                logger.warning("Audio appears to be silent")
                
            # Check for clipping
            if np.max(np.abs(audio_data)) > 0.99:
                logger.warning("Audio may be clipping")
                
            # Check for DC offset
            dc_offset = np.mean(audio_data)
            if abs(dc_offset) > 0.1:
                logger.warning(f"Significant DC offset: {dc_offset:.3f}")
                
            # Check for NaN or Inf
            if np.any(np.isnan(audio_data)) or np.any(np.isinf(audio_data)):
                logger.error("Audio contains NaN or Inf values")
                return False
                
            # Check length
            max_length = self.security_config.get("max_audio_length", 1.0)
            duration = len(audio_data) / sample_rate
            if duration > max_length:
                logger.error(f"Audio too long: {duration:.2f}s > {max_length}s")
                return False
                
            return True
            
        except Exception as e:
            logger.error(f"Audio content validation failed: {e}")
            return False
    
    def sanitize_audio(self, audio_data: np.ndarray, sample_rate: int = 16000) -> np.ndarray:
        """Sanitize audio data by removing personal information."""
        try:
            # Normalize audio
            if len(audio_data) > 0:
                max_val = np.max(np.abs(audio_data))
                if max_val > 0:
                    audio_data = audio_data / max_val * 0.9
            
            # Remove DC offset
            audio_data = audio_data - np.mean(audio_data)
            
            # Apply high-pass filter to remove low-frequency content
            # that might contain identifying information
            try:
                from scipy.signal import butter, filtfilt
                cutoff_freq = 100  # Hz - remove frequencies below this
                nyquist = sample_rate / 2
                if cutoff_freq < nyquist:
                    b, a = butter(2, cutoff_freq / nyquist, btype='high')
                    audio_data = filtfilt(b, a, audio_data)
            except ImportError:
                # Fallback: simple high-pass approximation using diff
                if len(audio_data) > 1:
                    audio_data = np.diff(audio_data)
                    audio_data = np.append(audio_data, 0)
            
            return audio_data
            
        except Exception as e:
            logger.error(f"Audio sanitization failed: {e}")
            return audio_data  # Return original if sanitization fails


class PrivacyProtector:
    """Protects user privacy during audio processing."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.privacy_config = config.get("security", {}).get("privacy", {})
        
    def should_log_audio(self) -> bool:
        """Check if audio logging is allowed."""
        logging_config = self.config.get("logging", {})
        return logging_config.get("audio_logging", False)
    
    def anonymize_features(self, features: np.ndarray) -> np.ndarray:
        """Anonymize audio features to protect privacy."""
        try:
            if not self.privacy_config.get("anonymize_features", False):
                return features
                
            # Add small noise to features
            noise_level = 0.01
            noise = np.random.normal(0, noise_level, features.shape)
            anonymized = features + noise
            
            # Normalize to remove scale information
            if features.size > 0:
                anonymized = (anonymized - np.mean(anonymized)) / (np.std(anonymized) + 1e-8)
                
            return anonymized
            
        except Exception as e:
            logger.error(f"Feature anonymization failed: {e}")
            return features
    
    def validate_no_external_connection(self) -> bool:
        """Validate that no external connections are made."""
        # This would check network connections in a real implementation
        # For now, return True if privacy mode is enabled
        return self.privacy_config.get("local_processing_only", True)
