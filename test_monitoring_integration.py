#!/usr/bin/env python3
"""
Test script for monitoring integration.
"""

import asyncio
import sys
import os
import time

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def test_monitoring_integration():
    """Test the monitoring integration."""
    print("🔍 Testing Monitoring Integration")
    print("=" * 50)
    
    try:
        # Import monitoring integration
        from tradingagents.monitoring.integration import get_monitoring_integration, start_monitoring, stop_monitoring
        
        print("✅ Successfully imported monitoring integration")
        
        # Get monitoring integration
        integration = get_monitoring_integration()
        print("✅ Successfully created monitoring integration")
        
        # Test recording some provider requests
        print("\n📊 Testing provider request recording...")
        
        # Record some test requests
        integration.record_provider_request("openai", "gpt-4", True, 1.2)
        integration.record_provider_request("chutes", "llama-3", True, 0.8)
        integration.record_provider_request("openai", "gpt-3.5-turbo", False, error_type="RateLimit", error_message="Rate limit exceeded")
        integration.record_provider_request("chutes", "llama-2", True, 1.5)
        
        print("✅ Successfully recorded test provider requests")
        
        # Get monitoring summary
        print("\n📈 Getting monitoring summary...")
        summary = integration.get_monitoring_summary()
        
        print(f"✅ Monitoring active: {summary['monitoring_active']}")
        print(f"✅ Registered providers: {summary['registered_providers']}")
        print(f"✅ Total requests: {summary['performance_metrics']['total_requests']}")
        print(f"✅ Total successful: {summary['performance_metrics']['total_successful']}")
        print(f"✅ Total failed: {summary['performance_metrics']['total_failed']}")
        print(f"✅ Active alerts: {summary['alert_statistics']['total_active']}")
        
        # Test dashboard data
        print("\n📊 Getting dashboard data...")
        dashboard_data = integration.get_dashboard_data()
        
        print("✅ Dashboard data retrieved successfully")
        print(f"✅ Overview available: {'overview' in dashboard_data}")
        print(f"✅ Provider performance available: {'provider_performance' in dashboard_data}")
        print(f"✅ System resources available: {'system_resources' in dashboard_data}")
        
        # Test alert evaluation
        print("\n🚨 Testing alert evaluation...")
        integration.evaluate_alerts()
        print("✅ Alert evaluation completed")
        
        # Test data export
        print("\n💾 Testing data export...")
        integration.export_monitoring_data("/tmp/test_monitoring")
        print("✅ Data export completed")
        
        print("\n🎉 All monitoring integration tests passed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

async def test_monitoring_start_stop():
    """Test starting and stopping monitoring."""
    print("\n🔄 Testing monitoring start/stop...")
    
    try:
        from tradingagents.monitoring.integration import start_monitoring, stop_monitoring
        
        # Start monitoring (will run for a short time)
        print("▶️ Starting monitoring...")
        await start_monitoring(metrics_interval=5, health_interval=10)
        print("✅ Monitoring started successfully")
        
        # Let it run for a few seconds
        await asyncio.sleep(3)
        
        # Stop monitoring
        print("⏹️ Stopping monitoring...")
        await stop_monitoring()
        print("✅ Monitoring stopped successfully")
        
        print("✅ Start/stop test completed")
        
    except Exception as e:
        print(f"❌ Start/stop test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

def test_individual_components():
    """Test individual monitoring components."""
    print("\n🧪 Testing individual components...")
    
    try:
        # Test metrics collector
        from tradingagents.monitoring.metrics import MetricsCollector
        collector = MetricsCollector()
        print("✅ MetricsCollector created successfully")
        
        # Test health checker
        from tradingagents.monitoring.health import HealthChecker
        health_checker = HealthChecker()
        print("✅ HealthChecker created successfully")
        
        # Test alert manager
        from tradingagents.monitoring.alerts import AlertManager
        alert_manager = AlertManager()
        print("✅ AlertManager created successfully")
        
        # Test dashboard
        from tradingagents.monitoring.dashboard import MonitoringDashboard
        dashboard = MonitoringDashboard(collector, health_checker, alert_manager)
        print("✅ MonitoringDashboard created successfully")
        
        print("✅ All individual components created successfully")
        
    except Exception as e:
        print(f"❌ Component test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

async def main():
    """Main test function."""
    print("🚀 Starting Monitoring Integration Tests")
    print("=" * 60)
    
    # Test individual components
    if not test_individual_components():
        return False
    
    # Test monitoring integration
    if not await test_monitoring_integration():
        return False
    
    # Test start/stop functionality
    if not await test_monitoring_start_stop():
        return False
    
    print("\n🎉 ALL TESTS PASSED! 🎉")
    print("Monitoring integration is working correctly.")
    return True

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)