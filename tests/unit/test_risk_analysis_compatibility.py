"""
Risk Analysis Compatibility Tests for Chutes.ai Provider.

This module tests that Chutes.ai provider integrates correctly with
trading analysis and risk management systems, ensuring compatibility
with existing trading workflows.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any, List
import json
import time
import requests

# Import trading components
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from tradingagents.providers.chutes_provider import ChutesProvider
from tradingagents.providers.base import LLMProviderAPIError


class TestRiskAnalysisCompatibility:
    """Test Chutes.ai compatibility with risk analysis systems."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.config = {"api_key": "test-key"}
        
        # Mock trading data scenarios
        self.market_data_sample = {
            "symbol": "AAPL",
            "price": 150.25,
            "volume": 1000000,
            "change": 2.5,
            "change_percent": 1.69,
            "technical_indicators": {
                "rsi": 65.2,
                "macd": 1.23,
                "bollinger_upper": 155.0,
                "bollinger_lower": 145.0
            },
            "news_sentiment": {
                "score": 0.7,
                "headlines": ["Apple announces new product", "Strong earnings report"]
            }
        }
        
        self.portfolio_data = {
            "total_value": 100000,
            "positions": [
                {"symbol": "AAPL", "shares": 100, "value": 15025},
                {"symbol": "GOOGL", "shares": 50, "value": 7500}
            ],
            "cash": 77500,
            "risk_metrics": {
                "beta": 1.2,
                "volatility": 0.18,
                "sharpe_ratio": 1.5
            }
        }
        
        self.risk_parameters = {
            "max_position_size": 0.1,
            "max_portfolio_risk": 0.02,
            "stop_loss_percentage": 0.05,
            "risk_free_rate": 0.02
        }
    
    def test_trading_signal_generation_with_chutes(self):
        """Test that Chutes.ai can generate trading signals correctly."""
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            # Mock Chutes.ai response for trading signal
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{
                    "message": {
                        "content": json.dumps({
                            "signal": "BUY",
                            "confidence": 0.85,
                            "reasoning": "Strong technical indicators and positive news sentiment",
                            "target_price": 155.0,
                            "stop_loss": 145.0,
                            "position_size": 0.08,
                            "risk_score": 0.03
                        })
                    }
                }],
                "usage": {"prompt_tokens": 150, "completion_tokens": 80, "total_tokens": 230}
            }
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(self.config)
            
            # Generate trading signal
            prompt = f"""
            Analyze the following market data and provide a trading recommendation:
            
            Market Data: {json.dumps(self.market_data_sample, indent=2)}
            Portfolio: {json.dumps(self.portfolio_data, indent=2)}
            Risk Parameters: {json.dumps(self.risk_parameters, indent=2)}
            
            Provide a structured response with signal, confidence, reasoning, target price, stop loss, position size, and risk score.
            """
            
            response = provider.invoke("chutes-pro", prompt, temperature=0.3)
            
            # Parse the response
            signal_data = json.loads(response.content)
            
            # Validate signal structure
            assert "signal" in signal_data
            assert "confidence" in signal_data
            assert "reasoning" in signal_data
            assert "target_price" in signal_data
            assert "stop_loss" in signal_data
            assert "position_size" in signal_data
            assert "risk_score" in signal_data
            
            # Validate signal values
            assert signal_data["signal"] in ["BUY", "SELL", "HOLD"]
            assert 0 <= signal_data["confidence"] <= 1
            assert signal_data["target_price"] > 0
            assert signal_data["stop_loss"] > 0
            assert 0 <= signal_data["position_size"] <= 1
            assert signal_data["risk_score"] >= 0
            
            # Verify API call
            mock_session.post.assert_called_once()
            call_args = mock_session.post.call_args
            request_data = call_args[1]["json"]
            assert request_data["model"] == "chutes-pro"
            assert request_data["temperature"] == 0.3
    
    def test_risk_assessment_with_chutes(self):
        """Test that Chutes.ai can perform risk assessment correctly."""
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            # Mock Chutes.ai response for risk assessment
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{
                    "message": {
                        "content": json.dumps({
                            "overall_risk": "MODERATE",
                            "risk_score": 0.45,
                            "portfolio_beta": 1.2,
                            "volatility_risk": 0.18,
                            "concentration_risk": 0.25,
                            "market_risk": 0.35,
                            "recommendations": [
                                "Consider diversifying portfolio",
                                "Reduce position size in high-beta stocks",
                                "Implement tighter stop-losses"
                            ],
                            "stress_test_results": {
                                "market_crash_scenario": -0.15,
                                "volatility_spike_scenario": -0.08,
                                "interest_rate_hike_scenario": -0.05
                            }
                        })
                    }
                }],
                "usage": {"prompt_tokens": 200, "completion_tokens": 120, "total_tokens": 320}
            }
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(self.config)
            
            # Generate risk assessment
            prompt = f"""
            Perform a comprehensive risk assessment for the following portfolio:
            
            Portfolio Data: {json.dumps(self.portfolio_data, indent=2)}
            Market Conditions: {json.dumps(self.market_data_sample, indent=2)}
            Risk Parameters: {json.dumps(self.risk_parameters, indent=2)}
            
            Provide structured risk analysis with overall risk level, risk scores, and recommendations.
            """
            
            response = provider.invoke("chutes-ultra", prompt, temperature=0.2)
            
            # Parse the response
            risk_data = json.loads(response.content)
            
            # Validate risk assessment structure
            assert "overall_risk" in risk_data
            assert "risk_score" in risk_data
            assert "portfolio_beta" in risk_data
            assert "volatility_risk" in risk_data
            assert "concentration_risk" in risk_data
            assert "market_risk" in risk_data
            assert "recommendations" in risk_data
            assert "stress_test_results" in risk_data
            
            # Validate risk values
            assert risk_data["overall_risk"] in ["LOW", "MODERATE", "HIGH", "CRITICAL"]
            assert 0 <= risk_data["risk_score"] <= 1
            assert isinstance(risk_data["portfolio_beta"], (int, float))
            assert isinstance(risk_data["recommendations"], list)
            assert isinstance(risk_data["stress_test_results"], dict)
            
            # Validate stress test scenarios
            stress_scenarios = risk_data["stress_test_results"]
            assert "market_crash_scenario" in stress_scenarios
            assert "volatility_spike_scenario" in stress_scenarios
            assert "interest_rate_hike_scenario" in stress_scenarios
    
    def test_portfolio_optimization_with_chutes(self):
        """Test that Chutes.ai can provide portfolio optimization recommendations."""
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            # Mock Chutes.ai response for portfolio optimization
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{
                    "message": {
                        "content": json.dumps({
                            "optimization_strategy": "BALANCED_GROWTH",
                            "target_allocation": {
                                "AAPL": 0.15,
                                "GOOGL": 0.10,
                                "MSFT": 0.12,
                                "Bonds": 0.30,
                                "Cash": 0.08,
                                "Other": 0.25
                            },
                            "expected_return": 0.12,
                            "expected_volatility": 0.14,
                            "sharpe_ratio": 0.71,
                            "rebalancing_actions": [
                                {"symbol": "AAPL", "action": "BUY", "amount": 5000},
                                {"symbol": "GOOGL", "action": "SELL", "amount": 2500},
                                {"symbol": "Bonds", "action": "BUY", "amount": 10000}
                            ],
                            "risk_metrics": {
                                "value_at_risk_95": 0.08,
                                "conditional_var": 0.12,
                                "maximum_drawdown": 0.15
                            }
                        })
                    }
                }],
                "usage": {"prompt_tokens": 250, "completion_tokens": 150, "total_tokens": 400}
            }
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(self.config)
            
            # Generate portfolio optimization
            prompt = f"""
            Optimize the following portfolio for maximum risk-adjusted returns:
            
            Current Portfolio: {json.dumps(self.portfolio_data, indent=2)}
            Risk Tolerance: MODERATE
            Investment Horizon: 5 years
            Market Outlook: BULLISH
            
            Provide detailed optimization recommendations with target allocations and specific actions.
            """
            
            response = provider.invoke("chutes-max", prompt, temperature=0.1)
            
            # Parse the response
            optimization_data = json.loads(response.content)
            
            # Validate optimization structure
            assert "optimization_strategy" in optimization_data
            assert "target_allocation" in optimization_data
            assert "expected_return" in optimization_data
            assert "expected_volatility" in optimization_data
            assert "sharpe_ratio" in optimization_data
            assert "rebalancing_actions" in optimization_data
            assert "risk_metrics" in optimization_data
            
            # Validate allocation sums to 1
            target_allocation = optimization_data["target_allocation"]
            allocation_sum = sum(target_allocation.values())
            assert abs(allocation_sum - 1.0) < 0.01  # Allow small rounding error
            
            # Validate rebalancing actions
            actions = optimization_data["rebalancing_actions"]
            for action in actions:
                assert "symbol" in action
                assert "action" in action
                assert action["action"] in ["BUY", "SELL", "HOLD"]
                assert "amount" in action
                assert action["amount"] > 0
    
    def test_market_sentiment_analysis_with_chutes(self):
        """Test that Chutes.ai can analyze market sentiment correctly."""
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            # Mock Chutes.ai response for sentiment analysis
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{
                    "message": {
                        "content": json.dumps({
                            "overall_sentiment": "BULLISH",
                            "sentiment_score": 0.72,
                            "confidence": 0.88,
                            "key_factors": [
                                {"factor": "Earnings Reports", "impact": 0.3, "sentiment": "POSITIVE"},
                                {"factor": "Economic Indicators", "impact": 0.2, "sentiment": "NEUTRAL"},
                                {"factor": "Market News", "impact": 0.25, "sentiment": "POSITIVE"},
                                {"factor": "Technical Analysis", "impact": 0.25, "sentiment": "POSITIVE"}
                            ],
                            "sector_sentiments": {
                                "Technology": "BULLISH",
                                "Healthcare": "NEUTRAL",
                                "Finance": "BULLISH",
                                "Energy": "BEARISH"
                            },
                            "time_horizon_sentiment": {
                                "short_term": "BULLISH",
                                "medium_term": "BULLISH",
                                "long_term": "NEUTRAL"
                            }
                        })
                    }
                }],
                "usage": {"prompt_tokens": 180, "completion_tokens": 100, "total_tokens": 280}
            }
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(self.config)
            
            # Generate sentiment analysis
            prompt = f"""
            Analyze market sentiment based on the following data:
            
            Market Data: {json.dumps(self.market_data_sample, indent=2)}
            Recent News: {json.dumps(self.market_data_sample["news_sentiment"], indent=2)}
            
            Provide comprehensive sentiment analysis with overall sentiment, key factors, and sector breakdowns.
            """
            
            response = provider.invoke("chutes-pro", prompt, temperature=0.4)
            
            # Parse the response
            sentiment_data = json.loads(response.content)
            
            # Validate sentiment structure
            assert "overall_sentiment" in sentiment_data
            assert "sentiment_score" in sentiment_data
            assert "confidence" in sentiment_data
            assert "key_factors" in sentiment_data
            assert "sector_sentiments" in sentiment_data
            assert "time_horizon_sentiment" in sentiment_data
            
            # Validate sentiment values
            assert sentiment_data["overall_sentiment"] in ["BULLISH", "BEARISH", "NEUTRAL"]
            assert -1 <= sentiment_data["sentiment_score"] <= 1
            assert 0 <= sentiment_data["confidence"] <= 1
            
            # Validate key factors
            factors = sentiment_data["key_factors"]
            for factor in factors:
                assert "factor" in factor
                assert "impact" in factor
                assert "sentiment" in factor
                assert factor["sentiment"] in ["POSITIVE", "NEGATIVE", "NEUTRAL"]
                assert 0 <= factor["impact"] <= 1
    
    def test_volatility_forecasting_with_chutes(self):
        """Test that Chutes.ai can forecast market volatility."""
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            # Mock Chutes.ai response for volatility forecasting
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{
                    "message": {
                        "content": json.dumps({
                            "current_volatility": 0.18,
                            "forecast_1d": 0.20,
                            "forecast_1w": 0.22,
                            "forecast_1m": 0.25,
                            "volatility_trend": "INCREASING",
                            "confidence_intervals": {
                                "1d": {"lower": 0.15, "upper": 0.25},
                                "1w": {"lower": 0.17, "upper": 0.27},
                                "1m": {"lower": 0.20, "upper": 0.30}
                            },
                            "contributing_factors": [
                                {"factor": "Earnings Season", "impact": 0.3},
                                {"factor": "Fed Meeting", "impact": 0.4},
                                {"factor": "Geopolitical Events", "impact": 0.2},
                                {"factor": "Market Liquidity", "impact": 0.1}
                            ],
                            "risk_implications": {
                                "position_sizing": "REDUCE",
                                "stop_loss_tightening": "RECOMMENDED",
                                "hedging_strategy": "OPTIONS"
                            }
                        })
                    }
                }],
                "usage": {"prompt_tokens": 160, "completion_tokens": 90, "total_tokens": 250}
            }
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(self.config)
            
            # Generate volatility forecast
            prompt = f"""
            Forecast market volatility based on current conditions:
            
            Current Market Data: {json.dumps(self.market_data_sample, indent=2)}
            Historical Volatility: 0.16
            Market Conditions: Earnings season, upcoming Fed meeting
            
            Provide detailed volatility forecast with confidence intervals and risk implications.
            """
            
            response = provider.invoke("chutes-ultra", prompt, temperature=0.2)
            
            # Parse the response
            volatility_data = json.loads(response.content)
            
            # Validate volatility structure
            assert "current_volatility" in volatility_data
            assert "forecast_1d" in volatility_data
            assert "forecast_1w" in volatility_data
            assert "forecast_1m" in volatility_data
            assert "volatility_trend" in volatility_data
            assert "confidence_intervals" in volatility_data
            assert "contributing_factors" in volatility_data
            assert "risk_implications" in volatility_data
            
            # Validate volatility values
            assert volatility_data["current_volatility"] >= 0
            assert volatility_data["forecast_1d"] >= 0
            assert volatility_data["forecast_1w"] >= 0
            assert volatility_data["forecast_1m"] >= 0
            assert volatility_data["volatility_trend"] in ["INCREASING", "DECREASING", "STABLE"]
            
            # Validate confidence intervals
            intervals = volatility_data["confidence_intervals"]
            for period, interval in intervals.items():
                assert "lower" in interval
                assert "upper" in interval
                assert interval["lower"] <= interval["upper"]
    
    def test_error_handling_in_trading_context(self):
        """Test error handling when Chutes.ai fails during trading analysis."""
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            # Mock API failure
            mock_session.post.side_effect = requests.exceptions.ConnectionError()
            
            provider = ChutesProvider(self.config)
            
            # Attempt trading analysis
            with pytest.raises(LLMProviderAPIError, match="Failed to connect"):
                provider.invoke("chutes-pro", "Analyze this trading opportunity")
    
    def test_response_time_for_trading_decisions(self):
        """Test that Chutes.ai responds quickly enough for trading decisions."""
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            # Mock fast response
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{"message": {"content": "BUY"}}],
                "usage": {"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150}
            }
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(self.config)
            
            # Measure response time
            start_time = time.time()
            response = provider.invoke("chutes-fast", "Quick trading decision needed")
            end_time = time.time()
            
            response_time = end_time - start_time
            
            # Should be fast for trading decisions (under 5 seconds)
            assert response_time < 5.0
            assert response.content == "BUY"
    
    def test_consistency_across_different_models(self):
        """Test consistency of responses across different Chutes.ai models."""
        models_to_test = ["chutes-fast", "chutes-quick", "chutes-pro", "chutes-ultra"]
        responses = {}
        
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            for model in models_to_test:
                # Mock response for each model
                mock_response = Mock()
                mock_response.status_code = 200
                mock_response.json.return_value = {
                    "choices": [{"message": {"content": f"Signal from {model}: BUY"}}],
                    "usage": {"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150}
                }
                mock_session.post.return_value = mock_response
                
                provider = ChutesProvider(self.config)
                response = provider.invoke(model, "Analyze AAPL for trading signal")
                responses[model] = response.content
            
            # All models should provide valid trading signals
            for model, response in responses.items():
                assert "BUY" in response or "SELL" in response or "HOLD" in response
                assert model in response
    
    def test_structured_data_parsing(self):
        """Test that Chutes.ai can parse and respond to structured trading data."""
        with patch('requests.Session') as mock_session_class:
            mock_session = Mock()
            mock_session_class.return_value = mock_session
            
            # Mock response with structured data
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{
                    "message": {
                        "content": json.dumps({
                            "analysis": {
                                "technical_score": 0.75,
                                "fundamental_score": 0.80,
                                "sentiment_score": 0.70
                            },
                            "recommendation": {
                                "action": "BUY",
                                "confidence": 0.82,
                                "reasoning": "Strong fundamentals and positive sentiment"
                            }
                        })
                    }
                }],
                "usage": {"prompt_tokens": 200, "completion_tokens": 100, "total_tokens": 300}
            }
            mock_session.post.return_value = mock_response
            
            provider = ChutesProvider(self.config)
            
            # Send structured data
            structured_prompt = {
                "request_type": "trading_analysis",
                "symbol": "AAPL",
                "timeframe": "1D",
                "indicators": ["RSI", "MACD", "BB"],
                "data": self.market_data_sample
            }
            
            response = provider.invoke("chutes-pro", json.dumps(structured_prompt))
            
            # Parse structured response
            response_data = json.loads(response.content)
            
            # Validate structure
            assert "analysis" in response_data
            assert "recommendation" in response_data
            
            # Validate analysis scores
            analysis = response_data["analysis"]
            assert "technical_score" in analysis
            assert "fundamental_score" in analysis
            assert "sentiment_score" in analysis
            
            # Validate recommendation
            recommendation = response_data["recommendation"]
            assert "action" in recommendation
            assert "confidence" in recommendation
            assert "reasoning" in recommendation


if __name__ == "__main__":
    pytest.main([__file__])