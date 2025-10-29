#!/usr/bin/env python3
"""
Level 2b Deployment Configuration Script
Validates and sets up embedding provider integration for staging/production

This script ensures all Level 2b components are properly configured
and ready for deployment validation.
"""

import os
import sys
import json
import yaml
from pathlib import Path
from typing import Dict, Tuple

# Configuration paths
PROJECT_ROOT = Path(__file__).parent.parent
CONFIG_PATH = PROJECT_ROOT / "config" / "llm_providers.yaml"
ENV_PATH = PROJECT_ROOT / ".env"
ENV_EXAMPLE_PATH = PROJECT_ROOT / ".env.example"


class DeploymentValidator:
    """Validates Level 2b deployment readiness."""

    def __init__(self):
        self.errors = []
        self.warnings = []
        self.info = []
        self.config = None

    def validate_all(self) -> bool:
        """Run all validation checks."""
        print("=" * 80)
        print("LEVEL 2B DEPLOYMENT VALIDATOR")
        print("=" * 80)
        print()

        checks = [
            ("Configuration File", self.check_config_file),
            ("Embedding Models", self.check_embedding_models),
            ("Environment Variables", self.check_environment),
            ("Required Packages", self.check_packages),
            ("Level 2b Components", self.check_level2b_components),
        ]

        for check_name, check_func in checks:
            print(f"Checking {check_name}...", end=" ")
            try:
                result = check_func()
                print("✓" if result else "✗")
            except Exception as e:
                print(f"✗ ({e})")
                self.errors.append(f"{check_name}: {str(e)}")

        self.print_summary()
        return len(self.errors) == 0

    def check_config_file(self) -> bool:
        """Verify configuration file exists and is valid."""
        if not CONFIG_PATH.exists():
            self.errors.append(f"Configuration file not found: {CONFIG_PATH}")
            return False

        try:
            with open(CONFIG_PATH) as f:
                self.config = yaml.safe_load(f)
            self.info.append(f"Configuration loaded from {CONFIG_PATH}")
            return True
        except Exception as e:
            self.errors.append(f"Failed to load configuration: {e}")
            return False

    def check_embedding_models(self) -> bool:
        """Verify embedding models are configured."""
        if not self.config:
            return False

        embeddings = self.config.get("embeddings")
        if not embeddings:
            self.errors.append("No embeddings section in configuration")
            return False

        providers = embeddings.get("openai"), embeddings.get("chutes")
        if not any(providers):
            self.errors.append("No embedding providers configured")
            return False

        # Count models
        openai_models = len(embeddings.get("openai", {}).get("models", {}))
        chutes_models = len(embeddings.get("chutes", {}).get("models", {}))

        self.info.append(f"OpenAI embedding models: {openai_models}")
        self.info.append(f"Chutes.ai embedding models: {chutes_models}")
        return True

    def check_environment(self) -> bool:
        """Check environment variable setup."""
        required_keys = ["OPENAI_API_KEY"]
        optional_keys = ["CHUTES_API_KEY", "EMBEDDING_PROVIDER", "EMBEDDING_MODEL"]

        # Load .env if it exists
        env_vars = {}
        if ENV_PATH.exists():
            with open(ENV_PATH) as f:
                for line in f:
                    if "=" in line and not line.startswith("#"):
                        key, value = line.split("=", 1)
                        env_vars[key.strip()] = value.strip()

        # Check for environment variables
        found_vars = []
        for key in required_keys:
            if os.getenv(key) or key in env_vars:
                found_vars.append(key)
            else:
                self.warnings.append(f"Required API key not set: {key}")

        for key in optional_keys:
            if os.getenv(key) or key in env_vars:
                found_vars.append(key)

        self.info.append(f"Environment variables configured: {len(found_vars)}")
        return len(found_vars) > 0

    def check_packages(self) -> bool:
        """Verify required packages are installed."""
        required = ["openai", "chromadb"]
        optional = ["requests"]  # For Chutes.ai

        missing = []
        for package in required:
            try:
                __import__(package)
            except ImportError:
                missing.append(package)

        if missing:
            self.errors.append(f"Missing required packages: {', '.join(missing)}")
            return False

        self.info.append("All required packages installed")
        return True

    def check_level2b_components(self) -> bool:
        """Verify Level 2b files are in place."""
        required_files = [
            "tradingagents/llm_providers/get_embedding.py",
            "scripts/test_embedding_comparison.py",
            "docs/LEVEL_2B_EMBEDDING_INTEGRATION.md",
        ]

        missing = []
        for file_path in required_files:
            full_path = PROJECT_ROOT / file_path
            if not full_path.exists():
                missing.append(file_path)

        if missing:
            self.errors.append(f"Missing Level 2b files: {', '.join(missing)}")
            return False

        self.info.append(f"All Level 2b components found ({len(required_files)} files)")
        return True

    def print_summary(self) -> None:
        """Print validation summary."""
        print()
        print("=" * 80)
        print("VALIDATION SUMMARY")
        print("=" * 80)

        if self.info:
            print("\n✓ INFO:")
            for msg in self.info:
                print(f"  • {msg}")

        if self.warnings:
            print("\n⚠ WARNINGS:")
            for msg in self.warnings:
                print(f"  • {msg}")

        if self.errors:
            print("\n✗ ERRORS:")
            for msg in self.errors:
                print(f"  • {msg}")
            print("\n⚠ Deployment validation FAILED")
            print("Please fix the errors above before deploying.\n")
        else:
            print("\n✅ ALL CHECKS PASSED")
            print("Level 2b is ready for deployment!\n")


def print_deployment_guide() -> None:
    """Print deployment guide."""
    print("=" * 80)
    print("DEPLOYMENT GUIDE")
    print("=" * 80)
    print()
    print("Step 1: Set up Chutes.ai (optional for cost optimization)")
    print("  $ export CHUTES_API_KEY='your-chutes-api-key'")
    print()
    print("Step 2: Configure embedding provider (optional)")
    print("  $ export EMBEDDING_PROVIDER=chutes")
    print("  $ export EMBEDDING_MODEL=e5-large-v2")
    print()
    print("Step 3: Test configuration")
    print("  $ python scripts/test_embedding_comparison.py")
    print()
    print("Step 4: Deploy to staging")
    print("  Deploy Level 2b configuration to staging environment")
    print()
    print("Step 5: Validate in staging")
    print("  • Test embedding quality")
    print("  • Monitor cost metrics")
    print("  • Validate provider switching")
    print()
    print("Step 6: Deploy to production")
    print("  • Follow gradual rollout plan (see documentation)")
    print("  • Monitor quality metrics")
    print("  • Track cost savings")
    print()


if __name__ == "__main__":
    validator = DeploymentValidator()
    success = validator.validate_all()

    print()
    print_deployment_guide()

    sys.exit(0 if success else 1)
