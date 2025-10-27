#!/usr/bin/env python3
"""
Code quality checks and linting for the trading agents project.

This script runs comprehensive code quality checks including:
- Code formatting (black, isort)
- Linting (flake8)
- Type checking (mypy)
- Security checks (bandit)
- Complexity analysis (xenon)
- Documentation checks (pydocstyle)
- Test coverage analysis
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from typing import Dict, List, Tuple, Any


class QualityChecker:
    """Run comprehensive code quality checks."""
    
    def __init__(self, project_root: str = None):
        """Initialize quality checker."""
        self.project_root = Path(project_root) if project_root else Path.cwd()
        self.results = {}
        
    def run_command(self, cmd: List[str], description: str) -> Tuple[bool, str]:
        """Run a command and return success status and output."""
        print(f"\n🔍 Running: {description}")
        print(f"Command: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            success = result.returncode == 0
            output = result.stdout if success else result.stderr
            
            print(f"Status: {'✅ PASS' if success else '❌ FAIL'}")
            if output.strip():
                print(f"Output:\n{output}")
            
            return success, output
            
        except subprocess.TimeoutExpired:
            print("❌ FAIL: Command timed out")
            return False, "Command timed out after 5 minutes"
        except Exception as e:
            print(f"❌ FAIL: {e}")
            return False, str(e)
    
    def check_black_formatting(self) -> bool:
        """Check code formatting with black."""
        cmd = [
            "python", "-m", "black",
            "--check", "--diff",
            "--line-length", "88",
            "tradingagents/",
            "tests/",
            "cli/",
            "webui/"
        ]
        success, output = self.run_command(cmd, "Black code formatting check")
        self.results["black"] = {"success": success, "output": output}
        return success
    
    def check_isort_imports(self) -> bool:
        """Check import sorting with isort."""
        cmd = [
            "python", "-m", "isort",
            "--check-only", "--diff",
            "--profile", "black",
            "--line-length", "88",
            "tradingagents/",
            "tests/",
            "cli/",
            "webui/"
        ]
        success, output = self.run_command(cmd, "Isort import sorting check")
        self.results["isort"] = {"success": success, "output": output}
        return success
    
    def check_flake8_linting(self) -> bool:
        """Check code quality with flake8."""
        cmd = [
            "python", "-m", "flake8",
            "--max-line-length", "88",
            "--extend-ignore", "E203,W503,E501",
            "--format", "json",
            "tradingagents/",
            "tests/",
            "cli/",
            "webui/"
        ]
        success, output = self.run_command(cmd, "Flake8 linting")
        
        # Parse JSON output for better reporting
        try:
            if output.strip():
                issues = json.loads(output)
                print(f"Found {len(issues)} flake8 issues:")
                for issue in issues[:10]:  # Show first 10 issues
                    print(f"  {issue['filename']}:{issue['line_number']} - {issue['text']}")
                if len(issues) > 10:
                    print(f"  ... and {len(issues) - 10} more issues")
        except json.JSONDecodeError:
            print(f"Flake8 output: {output}")
        
        self.results["flake8"] = {"success": success, "output": output}
        return success
    
    def check_mypy_types(self) -> bool:
        """Check type annotations with mypy."""
        cmd = [
            "python", "-m", "mypy",
            "--ignore-missing-imports",
            "--no-strict-optional",
            "--show-error-codes",
            "tradingagents/",
            "cli/",
            "webui/"
        ]
        success, output = self.run_command(cmd, "MyPy type checking")
        self.results["mypy"] = {"success": success, "output": output}
        return success
    
    def check_bandit_security(self) -> bool:
        """Check security issues with bandit."""
        cmd = [
            "python", "-m", "bandit",
            "-r", "tradingagents/",
            "-f", "json",
            "-o", "bandit-report.json"
        ]
        success, output = self.run_command(cmd, "Bandit security analysis")
        
        # Parse JSON output for better reporting
        try:
            report_file = self.project_root / "bandit-report.json"
            if report_file.exists():
                with open(report_file) as f:
                    report = json.load(f)
                
                issues = report.get("results", [])
                high_severity = [i for i in issues if i.get("issue_severity") == "HIGH"]
                medium_severity = [i for i in issues if i.get("issue_severity") == "MEDIUM"]
                
                print(f"Security issues found:")
                print(f"  High: {len(high_severity)}")
                print(f"  Medium: {len(medium_severity)}")
                print(f"  Low: {len(issues) - len(high_severity) - len(medium_severity)}")
                
                if high_severity:
                    print("High severity issues:")
                    for issue in high_severity[:5]:
                        print(f"  {issue.get('filename', 'unknown')}: {issue.get('issue_text', 'unknown')}")
        except Exception as e:
            print(f"Could not parse bandit report: {e}")
        
        self.results["bandit"] = {"success": success, "output": output}
        return success
    
    def check_xenon_complexity(self) -> bool:
        """Check code complexity with xenon."""
        cmd = [
            "python", "-m", "xenon",
            "--max-average", "A",
            "--max-modules", "B",
            "--max-absolute", "B",
            "tradingagents/"
        ]
        success, output = self.run_command(cmd, "Xenon complexity analysis")
        self.results["xenon"] = {"success": success, "output": output}
        return success
    
    def check_pydocstyle_docs(self) -> bool:
        """Check documentation with pydocstyle."""
        cmd = [
            "python", "-m", "pydocstyle",
            "--convention=google",
            "tradingagents/providers/"
        ]
        success, output = self.run_command(cmd, "Pydocstyle documentation check")
        self.results["pydocstyle"] = {"success": success, "output": output}
        return success
    
    def check_test_coverage(self) -> bool:
        """Check test coverage with pytest-cov."""
        cmd = [
            "python", "-m", "pytest",
            "--cov=tradingagents",
            "--cov-report=term-missing",
            "--cov-report=html:htmlcov",
            "--cov-report=json:coverage.json",
            "tests/",
            "-q"
        ]
        success, output = self.run_command(cmd, "Test coverage analysis")
        
        # Parse coverage JSON for better reporting
        try:
            coverage_file = self.project_root / "coverage.json"
            if coverage_file.exists():
                with open(coverage_file) as f:
                    coverage_data = json.load(f)
                
                total_coverage = coverage_data.get("totals", {}).get("percent_covered", 0)
                print(f"Overall test coverage: {total_coverage:.1f}%")
                
                # Show coverage by module
                files = coverage_data.get("files", {})
                for filename, file_data in files.items():
                    if "tradingagents" in filename:
                        file_coverage = file_data.get("summary", {}).get("percent_covered", 0)
                        print(f"  {filename}: {file_coverage:.1f}%")
        except Exception as e:
            print(f"Could not parse coverage report: {e}")
        
        self.results["coverage"] = {"success": success, "output": output}
        return success
    
    def check_provider_tests(self) -> bool:
        """Run specific provider tests."""
        cmd = [
            "python", "-m", "pytest",
            "tests/unit/test_registry.py",
            "tests/unit/test_base_provider.py",
            "tests/unit/test_openai_provider.py",
            "tests/unit/test_chutes_provider.py",
            "-v"
        ]
        success, output = self.run_command(cmd, "Provider unit tests")
        self.results["provider_tests"] = {"success": success, "output": output}
        return success
    
    def check_integration_tests(self) -> bool:
        """Run integration tests."""
        cmd = [
            "python", "-m", "pytest",
            "tests/integration/",
            "-v"
        ]
        success, output = self.run_command(cmd, "Integration tests")
        self.results["integration_tests"] = {"success": success, "output": output}
        return success
    
    def run_all_checks(self) -> Dict[str, Any]:
        """Run all quality checks."""
        print("🚀 Starting comprehensive code quality checks...")
        print(f"Project root: {self.project_root}")
        
        checks = [
            ("Provider Tests", self.check_provider_tests),
            ("Integration Tests", self.check_integration_tests),
            ("Test Coverage", self.check_test_coverage),
            ("Black Formatting", self.check_black_formatting),
            ("Isort Imports", self.check_isort_imports),
            ("Flake8 Linting", self.check_flake8_linting),
            ("MyPy Types", self.check_mypy_types),
            ("Bandit Security", self.check_bandit_security),
            ("Xenon Complexity", self.check_xenon_complexity),
            ("Pydocstyle Docs", self.check_pydocstyle_docs),
        ]
        
        results = {}
        passed = 0
        total = len(checks)
        
        for check_name, check_func in checks:
            try:
                success = check_func()
                results[check_name] = success
                if success:
                    passed += 1
            except Exception as e:
                print(f"❌ {check_name} failed with exception: {e}")
                results[check_name] = False
        
        # Generate summary
        print(f"\n📊 QUALITY CHECK SUMMARY")
        print(f"Passed: {passed}/{total}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        print(f"\n📋 DETAILED RESULTS:")
        for check_name, success in results.items():
            status = "✅ PASS" if success else "❌ FAIL"
            print(f"  {check_name}: {status}")
        
        return {
            "summary": {
                "passed": passed,
                "total": total,
                "success_rate": (passed/total)*100
            },
            "detailed": results,
            "full_results": self.results
        }
    
    def generate_quality_report(self) -> str:
        """Generate a comprehensive quality report."""
        results = self.run_all_checks()
        
        report = f"""
# Code Quality Report

## Summary
- **Overall Success Rate**: {results['summary']['success_rate']:.1f}%
- **Checks Passed**: {results['summary']['passed']}/{results['summary']['total']}

## Detailed Results

"""
        
        for check_name, success in results['detailed'].items():
            status = "✅ Passed" if success else "❌ Failed"
            report += f"### {check_name}\nStatus: {status}\n\n"
        
        report += """
## Recommendations

### High Priority (Failed Checks)
"""
        
        failed_checks = [name for name, success in results['detailed'].items() if not success]
        for check in failed_checks:
            report += f"- Fix {check} issues\n"
        
        report += """
### Medium Priority (All Checks)
- Maintain current code quality standards
- Add more unit tests to improve coverage
- Consider adding integration tests for new features
- Regular security reviews

### Quality Gates
For production deployment, ensure:
- All critical checks pass (Provider Tests, Integration Tests)
- Test coverage > 80%
- No high-severity security issues
- Code complexity within acceptable limits
"""
        
        return report


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run code quality checks")
    parser.add_argument(
        "--project-root",
        default=None,
        help="Project root directory (default: current directory)"
    )
    parser.add_argument(
        "--output",
        choices=["console", "report"],
        default="console",
        help="Output format"
    )
    parser.add_argument(
        "--check",
        choices=[
            "all", "provider-tests", "integration-tests", "coverage",
            "black", "isort", "flake8", "mypy", "bandit", "xenon", "pydocstyle"
        ],
        default="all",
        help="Specific check to run (default: all)"
    )
    
    args = parser.parse_args()
    
    checker = QualityChecker(args.project_root)
    
    if args.check == "all":
        if args.output == "report":
            report = checker.generate_quality_report()
            print(report)
            
            # Save report to file
            report_file = Path(args.project_root or ".") / "quality_report.md"
            with open(report_file, "w") as f:
                f.write(report)
            print(f"\n📄 Report saved to: {report_file}")
        else:
            checker.run_all_checks()
    else:
        # Run specific check
        check_map = {
            "provider-tests": checker.check_provider_tests,
            "integration-tests": checker.check_integration_tests,
            "coverage": checker.check_test_coverage,
            "black": checker.check_black_formatting,
            "isort": checker.check_isort_imports,
            "flake8": checker.check_flake8_linting,
            "mypy": checker.check_mypy_types,
            "bandit": checker.check_bandit_security,
            "xenon": checker.check_xenon_complexity,
            "pydocstyle": checker.check_pydocstyle_docs,
        }
        
        if args.check in check_map:
            check_map[args.check]()
        else:
            print(f"Unknown check: {args.check}")
            sys.exit(1)


if __name__ == "__main__":
    main()