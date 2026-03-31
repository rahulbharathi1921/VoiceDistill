"""Main entry point for AudioEdge training and real-time inference."""

import argparse
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.logger import setup_audio_logging
from src.utils.config_loader import load_audio_config
from src.utils.security import AudioSecurityValidator
from src.training.audio_trainer import AudioDistillationTrainer
from src.inference.real_time import RealTimeInference
from src.evaluation.benchmark import AudioModelBenchmark


def main() -> None:
    """Main function for AudioEdge.
    
    This function handles command line arguments, loads configuration,
    validates security and privacy settings, and runs training or inference.
    """
    parser = argparse.ArgumentParser(
        description="AudioEdge: Real-time Speech Command Recognition with Knowledge Distillation"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/default.yaml",
        help="Path to configuration file"
    )
    parser.add_argument(
        "--mode",
        type=str,
        choices=["train", "infer", "benchmark", "demo", "export"],
        default="train",
        help="Operation mode"
    )
    parser.add_argument(
        "--checkpoint",
        type=str,
        default=None,
        help="Path to model checkpoint for inference, demo, or export"
    )
    parser.add_argument(
        "--audio",
        type=str,
        default=None,
        help="Path to audio file for inference mode"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output path for exported model or results"
    )
    parser.add_argument(
        "--device",
        type=str,
        default="auto",
        help="Device to use (auto, cuda, cpu)"
    )
    parser.add_argument(
        "--privacy",
        action="store_true",
        default=True,
        help="Enable privacy mode (default: True)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = "DEBUG" if args.verbose else "INFO"
    logger = setup_audio_logging(log_level=log_level)
    
    logger.info(f"Starting AudioEdge in {args.mode} mode")
    logger.info(f"Privacy mode: {args.privacy}")
    logger.info(f"Using configuration: {args.config}")
    
    # Load configuration
    config = load_audio_config(args.config)
    
    # Update privacy mode
    config["security"]["privacy"]["local_processing_only"] = args.privacy
    
    # Validate security and privacy settings
    security_validator = AudioSecurityValidator(config)
    if not security_validator.validate():
        logger.error("Security validation failed. Exiting.")
        sys.exit(1)
    
    # Set device
    if args.device != "auto":
        config["training"]["device"] = args.device
    
    if args.mode == "train":
        # Training mode
        trainer = AudioDistillationTrainer(config)
        trainer.train()
        trainer.evaluate()
        
    elif args.mode == "infer":
        # Inference mode (single audio file)
        if not args.checkpoint:
            logger.error("Checkpoint path required for inference mode")
            sys.exit(1)
        if not args.audio:
            logger.error("Audio file path required for inference mode")
            sys.exit(1)
            
        trainer = AudioDistillationTrainer(config)
        trainer.load_checkpoint(args.checkpoint)
        
        result = trainer.inference(args.audio)
        logger.info(f"Inference result: {result}")
        
    elif args.mode == "demo":
        # Real-time demo mode
        if not args.checkpoint:
            logger.error("Checkpoint path required for demo mode")
            sys.exit(1)
            
        logger.info("Starting real-time audio inference demo...")
        logger.info("Press Ctrl+C to stop")
        
        inference = RealTimeInference(
            model_path=args.checkpoint,
            config=config
        )
        inference.start_stream()
        
    elif args.mode == "benchmark":
        # Benchmark mode
        benchmark = AudioModelBenchmark(config)
        if args.checkpoint:
            benchmark.load_model(args.checkpoint)
        
        results = benchmark.run()
        benchmark.print_results(results)
        
    elif args.mode == "export":
        # Export mode
        if not args.checkpoint:
            logger.error("Checkpoint path required for export mode")
            sys.exit(1)
            
        trainer = AudioDistillationTrainer(config)
        trainer.load_checkpoint(args.checkpoint)
        
        output_path = args.output or f"exported_audio_model_{args.checkpoint.stem}"
        trainer.export_model(output_path, format="onnx")
        
        # Quantize for edge deployment
        if config["inference"]["quantization"]["enabled"]:
            quantized_path = f"{output_path}_quantized.tflite"
            trainer.quantize_model(output_path, quantized_path)
            logger.info(f"Quantized model saved to {quantized_path}")
        
        logger.info(f"Model exported to {output_path}")
    
    logger.info("AudioEdge completed successfully")


if __name__ == "__main__":
    main()
