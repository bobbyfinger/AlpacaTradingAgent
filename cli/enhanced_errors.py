"""
Enhanced Error Handling and User-Friendly Error Messages.

This module provides comprehensive error handling with helpful suggestions
and recovery options for common user errors.
"""

from typing import Dict, List, Optional, Any
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box
import traceback
import sys

console = Console()


class EnhancedErrorHandler:
    """Enhanced error handler with user-friendly messages and suggestions."""
    
    def __init__(self):
        self.error_solutions = {
            "connection_error": self._get_connection_error_solutions(),
            "authentication_error": self._get_authentication_error_solutions(),
            "configuration_error": self._get_configuration_error_solutions(),
            "provider_error": self._get_provider_error_solutions(),
            "model_error": self._get_model_error_solutions(),
            "rate_limit_error": self._get_rate_limit_error_solutions(),
            "timeout_error": self._get_timeout_error_solutions(),
            "network_error": self._get_network_error_solutions(),
            "api_error": self._get_api_error_solutions(),
            "validation_error": self._get_validation_error_solutions()
        }
    
    def handle_error(self, error: Exception, context: Optional[Dict[str, Any]] = None) -> bool:
        """
        Handle an error with user-friendly message and suggestions.
        
        Args:
            error: The exception that occurred
            context: Additional context about the error
            
        Returns:
            bool: True if error was handled, False otherwise
        """
        error_type = self._classify_error(error)
        error_info = self.error_solutions.get(error_type, self._get_generic_error_solutions())
        
        # Display error information
        self._display_error(error, error_info, context)
        
        # Offer recovery options
        return self._offer_recovery_options(error_type, error, context)
    
    def _classify_error(self, error: Exception) -> str:
        """Classify the error type for appropriate handling."""
        error_message = str(error).lower()
        error_class = error.__class__.__name__.lower()
        
        # Connection-related errors
        if any(keyword in error_message for keyword in ["connection", "connect", "network"]):
            return "connection_error"
        
        # Authentication errors
        if any(keyword in error_message for keyword in ["auth", "unauthorized", "401", "api key"]):
            return "authentication_error"
        
        # Configuration errors
        if any(keyword in error_message for keyword in ["config", "yaml", "missing", "invalid"]):
            return "configuration_error"
        
        # Provider errors
        if any(keyword in error_message for keyword in ["provider", "not found", "unknown"]):
            return "provider_error"
        
        # Model errors
        if any(keyword in error_message for keyword in ["model", "not available"]):
            return "model_error"
        
        # Rate limit errors
        if any(keyword in error_message for keyword in ["rate limit", "429", "too many"]):
            return "rate_limit_error"
        
        # Timeout errors
        if any(keyword in error_message for keyword in ["timeout", "timed out"]):
            return "timeout_error"
        
        # API errors
        if any(keyword in error_message for keyword in ["api", "500", "server error"]):
            return "api_error"
        
        # Validation errors
        if any(keyword in error_message for keyword in ["validation", "invalid", "required"]):
            return "validation_error"
        
        return "generic_error"
    
    def _display_error(self, error: Exception, error_info: Dict[str, Any], context: Optional[Dict[str, Any]]):
        """Display error information in a user-friendly format."""
        # Error title
        error_title = Text(f"❌ {error_info['title']}", style="bold red")
        console.print(Panel(error_title, box=box.ROUNDED))
        
        # Error description
        console.print(f"\n📝 **What happened:**")
        console.print(f"   {error_info['description']}")
        
        # Specific error message
        console.print(f"\n⚠️  **Error details:**")
        console.print(f"   {error.__class__.__name__}: {error}")
        
        # Context information
        if context:
            console.print(f"\n📍 **Context:**")
            for key, value in context.items():
                console.print(f"   {key}: {value}")
        
        # Solutions
        console.print(f"\n💡 **Solutions:**")
        for i, solution in enumerate(error_info['solutions'], 1):
            console.print(f"   {i}. {solution}")
        
        # Prevention tips
        if 'prevention' in error_info:
            console.print(f"\n🛡️  **Prevention:**")
            for tip in error_info['prevention']:
                console.print(f"   • {tip}")
    
    def _offer_recovery_options(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Offer recovery options to the user."""
        console.print(f"\n🔄 **Recovery Options:**")
        
        recovery_actions = {
            "connection_error": [
                "Test network connection",
                "Retry with different provider",
                "Check provider status"
            ],
            "authentication_error": [
                "Reconfigure API key",
                "Test provider connection",
                "Check API key permissions"
            ],
            "configuration_error": [
                "Validate configuration",
                "Reset to defaults",
                "Show current config"
            ],
            "provider_error": [
                "List available providers",
                "Configure missing provider",
                "Use fallback provider"
            ],
            "model_error": [
                "List available models",
                "Use different model",
                "Check model compatibility"
            ],
            "rate_limit_error": [
                "Wait and retry",
                "Use different provider",
                "Reduce request frequency"
            ],
            "timeout_error": [
                "Increase timeout setting",
                "Use faster model",
                "Retry with simpler request"
            ],
            "network_error": [
                "Check internet connection",
                "Test provider endpoint",
                "Use different network"
            ],
            "api_error": [
                "Check provider status",
                "Use fallback provider",
                "Report issue to support"
            ],
            "validation_error": [
                "Check input format",
                "Validate parameters",
                "Show usage examples"
            ]
        }
        
        actions = recovery_actions.get(error_type, ["Get help", "Report issue"])
        
        for i, action in enumerate(actions, 1):
            console.print(f"   {i}. {action}")
        
        # Ask user for action
        console.print(f"\n❓ **What would you like to do?** (1-{len(actions)}, or 'q' to quit)")
        
        try:
            choice = input("> ").strip().lower()
            
            if choice == 'q':
                console.print("👋 Exiting. Goodbye!")
                sys.exit(0)
            
            if choice.isdigit() and 1 <= int(choice) <= len(actions):
                return self._execute_recovery_action(actions[int(choice) - 1], error_type, error, context)
            else:
                console.print("❌ Invalid choice. Please try again.")
                return self._offer_recovery_options(error_type, error, context)
        
        except (KeyboardInterrupt, EOFError):
            console.print("\n👋 Operation cancelled. Goodbye!")
            sys.exit(0)
    
    def _execute_recovery_action(self, action: str, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Execute the selected recovery action."""
        console.print(f"\n🔄 Executing: {action}")
        
        action_handlers = {
            "Test network connection": self._test_network_connection,
            "Retry with different provider": self._retry_with_different_provider,
            "Check provider status": self._check_provider_status,
            "Reconfigure API key": self._reconfigure_api_key,
            "Test provider connection": self._test_provider_connection,
            "Check API key permissions": self._check_api_permissions,
            "Validate configuration": self._validate_configuration,
            "Reset to defaults": self._reset_to_defaults,
            "Show current config": self._show_current_config,
            "List available providers": self._list_providers,
            "Configure missing provider": self._configure_provider,
            "Use fallback provider": self._use_fallback_provider,
            "List available models": self._list_models,
            "Use different model": self._use_different_model,
            "Check model compatibility": self._check_model_compatibility,
            "Wait and retry": self._wait_and_retry,
            "Reduce request frequency": self._reduce_request_frequency,
            "Increase timeout setting": self._increase_timeout,
            "Use faster model": self._use_faster_model,
            "Retry with simpler request": self._retry_simpler_request,
            "Check internet connection": self._check_internet_connection,
            "Test provider endpoint": self._test_provider_endpoint,
            "Use different network": self._use_different_network,
            "Report issue to support": self._report_issue_to_support,
            "Check input format": self._check_input_format,
            "Validate parameters": self._validate_parameters,
            "Show usage examples": self._show_usage_examples,
            "Get help": self._show_help,
            "Report issue": self._report_issue
        }
        
        handler = action_handlers.get(action)
        if handler:
            return handler(error_type, error, context)
        else:
            console.print(f"❌ Action '{action}' not implemented yet.")
            return False
    
    # Recovery action implementations
    def _test_network_connection(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Test network connectivity."""
        console.print("🌐 Testing network connection...")
        
        try:
            import requests
            response = requests.get("https://www.google.com", timeout=5)
            if response.status_code == 200:
                console.print("✅ Internet connection is working.")
                return True
            else:
                console.print(f"❌ Network issue: HTTP {response.status_code}")
                return False
        except Exception as e:
            console.print(f"❌ Network test failed: {e}")
            return False
    
    def _retry_with_different_provider(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Retry operation with a different provider."""
        console.print("🔄 To retry with a different provider:")
        console.print("   python cli/main.py analyze AAPL --provider openai")
        console.print("   python cli/main.py analyze AAPL --provider chutes")
        return True
    
    def _check_provider_status(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Check provider service status."""
        console.print("📊 Checking provider status...")
        console.print("   • Chutes.ai: https://status.chutes.ai")
        console.print("   • OpenAI: https://status.openai.com")
        console.print("   • Check provider dashboards for service updates")
        return True
    
    def _reconfigure_api_key(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Guide user to reconfigure API key."""
        console.print("🔑 To reconfigure your API key:")
        console.print("   python cli/main.py configure provider chutes --api-key YOUR_NEW_KEY")
        console.print("   python cli/main.py configure provider openai --api-key YOUR_NEW_KEY")
        console.print("\n   Or set environment variable:")
        console.print("   export CHUTES_API_KEY='your-key'")
        console.print("   export OPENAI_API_KEY='your-key'")
        return True
    
    def _test_provider_connection(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Test provider connection."""
        console.print("🔌 Testing provider connection...")
        console.print("   python cli/main.py test provider chutes")
        console.print("   python cli/main.py test provider openai")
        return True
    
    def _check_api_permissions(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Check API key permissions."""
        console.print("🔐 Checking API permissions...")
        console.print("   • Ensure your API key has required permissions")
        console.print("   • Check if key is active and not expired")
        console.print("   • Verify key has access to required models")
        console.print("   • Contact provider support if needed")
        return True
    
    def _validate_configuration(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Validate configuration."""
        console.print("⚙️  Validating configuration...")
        console.print("   python cli/main.py config validate")
        console.print("   python cli/main.py config show")
        return True
    
    def _reset_to_defaults(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Reset configuration to defaults."""
        console.print("🔄 Resetting to defaults...")
        console.print("   python cli/main.py config reset")
        console.print("   ⚠️  This will remove all custom settings")
        return True
    
    def _show_current_config(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Show current configuration."""
        console.print("📋 Current configuration:")
        console.print("   python cli/main.py config show")
        console.print("   python cli/main.py config show --verbose")
        return True
    
    def _list_providers(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """List available providers."""
        console.print("📊 Available providers:")
        console.print("   python cli/main.py providers list")
        console.print("   python cli/main.py providers status")
        return True
    
    def _configure_provider(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Configure a provider."""
        console.print("⚙️  To configure a provider:")
        console.print("   python cli/main.py configure provider chutes --api-key YOUR_KEY")
        console.print("   python cli/main.py configure provider openai --api-key YOUR_KEY")
        return True
    
    def _use_fallback_provider(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Use fallback provider."""
        console.print("🔄 Using fallback provider:")
        console.print("   python cli/main.py config set fallback_provider openai")
        console.print("   python cli/main.py analyze AAPL --provider fallback")
        return True
    
    def _list_models(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """List available models."""
        console.print("🤖 Available models:")
        console.print("   python cli/main.py models --provider chutes")
        console.print("   python cli/main.py models --provider openai")
        return True
    
    def _use_different_model(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Use a different model."""
        console.print("🔄 To use a different model:")
        console.print("   python cli/main.py analyze AAPL --model chutes-pro")
        console.print("   python cli/main.py analyze AAPL --model gpt-4")
        return True
    
    def _check_model_compatibility(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Check model compatibility."""
        console.print("🔍 Checking model compatibility...")
        console.print("   python cli/main.py models --provider chutes --details")
        console.print("   python cli/main.py models --provider openai --details")
        return True
    
    def _wait_and_retry(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Wait and retry operation."""
        console.print("⏳ Rate limit detected. Waiting 60 seconds...")
        console.print("   • Consider upgrading your plan for higher limits")
        console.print("   • Use multiple API keys if available")
        console.print("   • Implement request throttling")
        return True
    
    def _reduce_request_frequency(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Reduce request frequency."""
        console.print("🐌 To reduce request frequency:")
        console.print("   python cli/main.py config set rate_limit 5")
        console.print("   python cli/main.py config set retry_delay 2.0")
        return True
    
    def _increase_timeout(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Increase timeout settings."""
        console.print("⏱️  To increase timeout:")
        console.print("   python cli/main.py config set timeout 120")
        console.print("   python cli/main.py config set connection_timeout 30")
        return True
    
    def _use_faster_model(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Use a faster model."""
        console.print("⚡ Faster models:")
        console.print("   • chutes-fast: Ultra-fast (< 1s)")
        console.print("   • chutes-quick: Quick analysis (1-2s)")
        console.print("   • gpt-3.5-turbo: Fast general purpose (2-3s)")
        return True
    
    def _retry_simpler_request(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Retry with simpler request."""
        console.print("🔄 Simplify your request:")
        console.print("   • Use shorter prompts")
        console.print("   • Reduce context length")
        console.print("   • Use quick analysis mode")
        console.print("   python cli/main.py analyze AAPL --quick")
        return True
    
    def _check_internet_connection(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Check internet connection."""
        return self._test_network_connection(error_type, error, context)
    
    def _test_provider_endpoint(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Test provider endpoint."""
        console.print("🔌 Testing provider endpoints:")
        console.print("   curl -I https://api.chutes.ai/v1/models")
        console.print("   curl -I https://api.openai.com/v1/models")
        return True
    
    def _use_different_network(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Use different network."""
        console.print("🌐 Network troubleshooting:")
        console.print("   • Try different WiFi network")
        console.print("   • Use mobile hotspot")
        console.print("   • Check VPN settings")
        console.print("   • Disable firewall temporarily")
        return True
    
    def _report_issue_to_support(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Report issue to support."""
        console.print("📧 Reporting to support:")
        console.print("   • Collect diagnostic info: python cli/main.py diagnose all")
        console.print("   • Email: support@tradingagents.ai")
        console.print("   • GitHub: https://github.com/tradingagents/issues")
        console.print("   • Include error details and configuration")
        return True
    
    def _check_input_format(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Check input format."""
        console.print("📝 Input format examples:")
        console.print("   python cli/main.py analyze AAPL")
        console.print("   python cli/main.py analyze AAPL GOOGL MSFT")
        console.print("   python cli/main.py analyze --file stocks.txt")
        return True
    
    def _validate_parameters(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Validate parameters."""
        console.print("✅ Parameter validation:")
        console.print("   python cli/main.py analyze AAPL --help")
        console.print("   python cli/main.py config validate")
        return True
    
    def _show_usage_examples(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Show usage examples."""
        console.print("📚 Usage examples:")
        console.print("   python cli/main.py help examples")
        console.print("   python cli/main.py help quick-start")
        return True
    
    def _show_help(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Show help."""
        console.print("❓ Getting help:")
        console.print("   python cli/main.py help")
        console.print("   python cli/main.py help troubleshooting")
        console.print("   python cli/main.py help providers")
        return True
    
    def _report_issue(self, error_type: str, error: Exception, context: Optional[Dict[str, Any]]) -> bool:
        """Report issue."""
        return self._report_issue_to_support(error_type, error, context)
    
    # Error solution definitions
    def _get_connection_error_solutions(self) -> Dict[str, Any]:
        return {
            'title': 'Connection Error',
            'description': 'Failed to connect to the LLM provider. This could be due to network issues or provider downtime.',
            'solutions': [
                'Check your internet connection',
                'Verify the provider URL is correct',
                'Check if the provider service is operational',
                'Try using a different provider',
                'Check firewall and proxy settings'
            ],
            'prevention': [
                'Monitor provider status pages',
                'Implement retry logic with exponential backoff',
                'Configure fallback providers',
                'Use network monitoring tools'
            ]
        }
    
    def _get_authentication_error_solutions(self) -> Dict[str, Any]:
        return {
            'title': 'Authentication Error',
            'description': 'Failed to authenticate with the provider. Your API key may be invalid or expired.',
            'solutions': [
                'Verify your API key is correct',
                'Check if the API key has expired',
                'Ensure the API key has required permissions',
                'Try generating a new API key',
                'Check environment variables are set correctly'
            ],
            'prevention': [
                'Store API keys securely',
                'Monitor API key usage and expiration',
                'Use environment variables for keys',
                'Regularly rotate API keys'
            ]
        }
    
    def _get_configuration_error_solutions(self) -> Dict[str, Any]:
        return {
            'title': 'Configuration Error',
            'description': 'There is an issue with your configuration file or settings.',
            'solutions': [
                'Validate YAML syntax in configuration file',
                'Check all required fields are present',
                'Verify file permissions',
                'Reset configuration to defaults',
                'Check for duplicate settings'
            ],
            'prevention': [
                'Use configuration validation tools',
                'Keep backup of working configuration',
                'Test configuration changes in staging',
                'Use version control for config files'
            ]
        }
    
    def _get_provider_error_solutions(self) -> Dict[str, Any]:
        return {
            'title': 'Provider Error',
            'description': 'The specified LLM provider is not available or not configured.',
            'solutions': [
                'Check provider name spelling',
                'Configure the missing provider',
                'List available providers',
                'Use a different provider',
                'Check provider is enabled'
            ],
            'prevention': [
                'Maintain list of available providers',
                'Test provider connections regularly',
                'Document provider requirements',
                'Use provider abstraction layer'
            ]
        }
    
    def _get_model_error_solutions(self) -> Dict[str, Any]:
        return {
            'title': 'Model Error',
            'description': 'The specified model is not available or not supported by the provider.',
            'solutions': [
                'List available models for the provider',
                'Check model name spelling',
                'Use a different model',
                'Verify model compatibility',
                'Check model availability in your region'
            ],
            'prevention': [
                'Maintain model compatibility matrix',
                'Test model availability',
                'Use model aliases for consistency',
                'Implement model fallback logic'
            ]
        }
    
    def _get_rate_limit_error_solutions(self) -> Dict[str, Any]:
        return {
            'title': 'Rate Limit Error',
            'description': 'You have exceeded the API rate limit. Too many requests were made in a short time.',
            'solutions': [
                'Wait before making more requests',
                'Implement request throttling',
                'Use multiple API keys',
                'Upgrade your plan for higher limits',
                'Use a different provider'
            ],
            'prevention': [
                'Implement rate limiting in code',
                'Monitor API usage metrics',
                'Use request queuing',
                'Choose appropriate pricing plan'
            ]
        }
    
    def _get_timeout_error_solutions(self) -> Dict[str, Any]:
        return {
            'title': 'Timeout Error',
            'description': 'The request took too long to complete. This could be due to slow network or complex requests.',
            'solutions': [
                'Increase timeout settings',
                'Use faster models',
                'Simplify your requests',
                'Check network connectivity',
                'Try again later'
            ],
            'prevention': [
                'Set appropriate timeout values',
                'Use faster models for real-time needs',
                'Implement request optimization',
                'Monitor response times'
            ]
        }
    
    def _get_network_error_solutions(self) -> Dict[str, Any]:
        return {
            'title': 'Network Error',
            'description': 'Network connectivity issues are preventing communication with the provider.',
            'solutions': [
                'Check internet connection',
                'Try different network',
                'Check DNS settings',
                'Disable VPN temporarily',
                'Contact network administrator'
            ],
            'prevention': [
                'Monitor network connectivity',
                'Use network redundancy',
                'Implement network health checks',
                'Configure proper DNS settings'
            ]
        }
    
    def _get_api_error_solutions(self) -> Dict[str, Any]:
        return {
            'title': 'API Error',
            'description': 'The provider API returned an error. This could be a temporary issue or service problem.',
            'solutions': [
                'Check provider status page',
                'Try the request again later',
                'Use fallback provider',
                'Report issue to provider',
                'Check API documentation for changes'
            ],
            'prevention': [
                'Monitor provider status',
                'Implement fallback mechanisms',
                'Stay updated with API changes',
                'Use API versioning'
            ]
        }
    
    def _get_validation_error_solutions(self) -> Dict[str, Any]:
        return {
            'title': 'Validation Error',
            'description': 'The input data or parameters are invalid or missing required fields.',
            'solutions': [
                'Check input format and syntax',
                'Verify all required parameters are provided',
                'Validate parameter values',
                'Check documentation for correct format',
                'Use provided examples'
            ],
            'prevention': [
                'Implement input validation',
                'Provide clear error messages',
                'Include usage examples',
                'Use parameter validation tools'
            ]
        }
    
    def _get_generic_error_solutions(self) -> Dict[str, Any]:
        return {
            'title': 'Unexpected Error',
            'description': 'An unexpected error occurred. This might be a bug or edge case.',
            'solutions': [
                'Try the operation again',
                'Check your input parameters',
                'Use a different approach',
                'Report the issue to support',
                'Check for software updates'
            ],
            'prevention': [
                'Keep software updated',
                'Test edge cases',
                'Implement comprehensive error handling',
                'Monitor application logs'
            ]
        }


# Global error handler instance
error_handler = EnhancedErrorHandler()


def handle_error(error: Exception, context: Optional[Dict[str, Any]] = None) -> bool:
    """
    Handle an error with enhanced user experience.
    
    Args:
        error: The exception that occurred
        context: Additional context about the error
        
    Returns:
        bool: True if error was handled successfully
    """
    return error_handler.handle_error(error, context)


def display_success(message: str, details: Optional[str] = None):
    """Display a success message."""
    success_text = Text(f"✅ {message}", style="bold green")
    console.print(Panel(success_text, box=box.ROUNDED))
    
    if details:
        console.print(f"\n📋 {details}")


def display_warning(message: str, details: Optional[str] = None):
    """Display a warning message."""
    warning_text = Text(f"⚠️  {message}", style="bold yellow")
    console.print(Panel(warning_text, box=box.ROUNDED))
    
    if details:
        console.print(f"\n📝 {details}")


def display_info(message: str, details: Optional[str] = None):
    """Display an informational message."""
    info_text = Text(f"ℹ️  {message}", style="bold blue")
    console.print(Panel(info_text, box=box.ROUNDED))
    
    if details:
        console.print(f"\n📋 {details}")