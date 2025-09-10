"""
CAT CHAT License Compliance Checker
Ensures all dependencies are commercial-use safe
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

class LicenseChecker:
    """Check license compliance for CAT CHAT dependencies"""
    
    # Commercial-safe licenses (can be used in commercial products)
    COMMERCIAL_SAFE_LICENSES = {
        'MIT', 'Apache-2.0', 'BSD-2-Clause', 'BSD-3-Clause', 
        'ISC', 'Unlicense', 'CC0-1.0', 'PostgreSQL', 'Zlib'
    }
    
    # Licenses that require review (may have commercial restrictions)
    REVIEW_REQUIRED_LICENSES = {
        'GPL-2.0', 'GPL-3.0', 'LGPL-2.1', 'LGPL-3.0', 'AGPL-3.0',
        'MPL-2.0', 'EPL-1.0', 'EPL-2.0', 'CDDL-1.0', 'OSL-3.0'
    }
    
    # Known problematic licenses for commercial use
    PROBLEMATIC_LICENSES = {
        'GPL-2.0-only', 'GPL-3.0-only', 'AGPL-3.0-only',
        'SSPL-1.0', 'BUSL-1.1', 'CC-BY-NC', 'CC-BY-NC-SA'
    }
    
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.results = {
            'safe_dependencies': [],
            'review_required': [],
            'problematic': [],
            'unknown': [],
            'summary': {}
        }
    
    def check_python_dependencies(self) -> Dict[str, Any]:
        """Check Python package licenses from requirements.txt"""
        requirements_file = self.project_root / "requirements.txt"
        
        if not requirements_file.exists():
            logger.warning("requirements.txt not found")
            return {}
        
        python_deps = {}
        with open(requirements_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    # Extract package name (handle version specifiers)
                    pkg_name = line.split('==')[0].split('>=')[0].split('<=')[0].split('<')[0].split('>')[0]
                    python_deps[pkg_name] = self._get_python_package_license(pkg_name)
        
        return python_deps
    
    def check_npm_dependencies(self) -> Dict[str, Any]:
        """Check NPM package licenses from package.json"""
        package_json = self.project_root / "frontend" / "package.json"
        
        if not package_json.exists():
            logger.warning("frontend/package.json not found")
            return {}
        
        npm_deps = {}
        try:
            with open(package_json, 'r') as f:
                package_data = json.load(f)
                
            # Check both dependencies and devDependencies
            for dep_type in ['dependencies', 'devDependencies']:
                if dep_type in package_data:
                    for pkg_name, version in package_data[dep_type].items():
                        npm_deps[pkg_name] = self._get_npm_package_license(pkg_name)
                        
        except json.JSONDecodeError:
            logger.error("Invalid JSON in package.json")
        
        return npm_deps
    
    def _get_python_package_license(self, package_name: str) -> Dict[str, str]:
        """Get license info for Python package"""
        # This is a simplified version - in practice, you'd query PyPI API
        known_licenses = {
            'flask': {'license': 'BSD-3-Clause', 'status': 'safe'},
            'requests': {'license': 'Apache-2.0', 'status': 'safe'},
            'openai': {'license': 'MIT', 'status': 'safe'},
            'anthropic': {'license': 'MIT', 'status': 'safe'},
            'numpy': {'license': 'BSD-3-Clause', 'status': 'safe'},
            'pandas': {'license': 'BSD-3-Clause', 'status': 'safe'},
            'pillow': {'license': 'HPND', 'status': 'safe'},  # Historical Permission Notice and Disclaimer
            'opencv-python': {'license': 'MIT', 'status': 'safe'},
            'sentence-transformers': {'license': 'Apache-2.0', 'status': 'safe'},
            'elevenlabs': {'license': 'MIT', 'status': 'safe'},
        }
        
        return known_licenses.get(package_name.lower(), {'license': 'Unknown', 'status': 'unknown'})
    
    def _get_npm_package_license(self, package_name: str) -> Dict[str, str]:
        """Get license info for NPM package"""
        # Known NPM package licenses
        known_licenses = {
            'react': {'license': 'MIT', 'status': 'safe'},
            'react-dom': {'license': 'MIT', 'status': 'safe'},
            'framer-motion': {'license': 'MIT', 'status': 'safe'},
            'axios': {'license': 'MIT', 'status': 'safe'},
            'chart.js': {'license': 'MIT', 'status': 'safe'},
            'react-chartjs-2': {'license': 'MIT', 'status': 'safe'},
            'emoji-js': {'license': 'MIT', 'status': 'safe'},
            'vite': {'license': 'MIT', 'status': 'safe'},
            'electron': {'license': 'MIT', 'status': 'safe'},
        }
        
        return known_licenses.get(package_name.lower(), {'license': 'Unknown', 'status': 'unknown'})
    
    def categorize_license(self, license_name: str) -> str:
        """Categorize license by commercial safety"""
        license_upper = license_name.upper()
        
        if any(safe_license.upper() in license_upper for safe_license in self.COMMERCIAL_SAFE_LICENSES):
            return 'safe'
        elif any(review_license.upper() in license_upper for review_license in self.REVIEW_REQUIRED_LICENSES):
            return 'review_required'
        elif any(problem_license.upper() in license_upper for problem_license in self.PROBLEMATIC_LICENSES):
            return 'problematic'
        else:
            return 'unknown'
    
    def run_full_audit(self) -> Dict[str, Any]:
        """Run complete license audit"""
        logger.info("Starting license compliance audit...")
        
        # Check Python dependencies
        python_deps = self.check_python_dependencies()
        
        # Check NPM dependencies  
        npm_deps = self.check_npm_dependencies()
        
        # Categorize all dependencies
        all_deps = {**python_deps, **npm_deps}
        
        for pkg_name, license_info in all_deps.items():
            license_name = license_info.get('license', 'Unknown')
            status = self.categorize_license(license_name)
            
            dep_info = {
                'name': pkg_name,
                'license': license_name,
                'type': 'python' if pkg_name in python_deps else 'npm'
            }
            
            if status == 'safe':
                self.results['safe_dependencies'].append(dep_info)
            elif status == 'review_required':
                self.results['review_required'].append(dep_info)
            elif status == 'problematic':
                self.results['problematic'].append(dep_info)
            else:
                self.results['unknown'].append(dep_info)
        
        # Generate summary
        self.results['summary'] = {
            'total_dependencies': len(all_deps),
            'safe_count': len(self.results['safe_dependencies']),
            'review_count': len(self.results['review_required']),
            'problematic_count': len(self.results['problematic']),
            'unknown_count': len(self.results['unknown']),
            'compliance_score': self._calculate_compliance_score()
        }
        
        return self.results
    
    def _calculate_compliance_score(self) -> float:
        """Calculate overall compliance score (0-100)"""
        total = self.results['summary']['total_dependencies']
        if total == 0:
            return 100.0
        
        safe = len(self.results['safe_dependencies'])
        review = len(self.results['review_required'])
        problematic = len(self.results['problematic'])
        
        # Safe = 100%, Review = 50%, Problematic = 0%, Unknown = 25%
        score = (safe * 100 + review * 50 + len(self.results['unknown']) * 25) / total
        return round(score, 1)
    
    def generate_report(self) -> str:
        """Generate human-readable compliance report"""
        report = []
        report.append("=" * 60)
        report.append("CAT CHAT LICENSE COMPLIANCE REPORT")
        report.append("=" * 60)
        report.append("")
        
        summary = self.results['summary']
        report.append(f"Total Dependencies: {summary['total_dependencies']}")
        report.append(f"Compliance Score: {summary['compliance_score']}%")
        report.append("")
        
        report.append(f"✅ Commercial-Safe: {summary['safe_count']}")
        report.append(f"⚠️  Review Required: {summary['review_count']}")
        report.append(f"❌ Problematic: {summary['problematic_count']}")
        report.append(f"❓ Unknown: {summary['unknown_count']}")
        report.append("")
        
        if self.results['problematic']:
            report.append("🚨 PROBLEMATIC LICENSES (Action Required):")
            report.append("-" * 40)
            for dep in self.results['problematic']:
                report.append(f"  • {dep['name']} ({dep['type']}) - {dep['license']}")
            report.append("")
        
        if self.results['review_required']:
            report.append("⚠️  LICENSES REQUIRING REVIEW:")
            report.append("-" * 40)
            for dep in self.results['review_required']:
                report.append(f"  • {dep['name']} ({dep['type']}) - {dep['license']}")
            report.append("")
        
        if self.results['unknown']:
            report.append("❓ UNKNOWN LICENSES (Investigate):")
            report.append("-" * 40)
            for dep in self.results['unknown']:
                report.append(f"  • {dep['name']} ({dep['type']}) - {dep['license']}")
            report.append("")
        
        report.append("RECOMMENDATIONS:")
        report.append("-" * 20)
        
        if summary['problematic_count'] > 0:
            report.append("🔴 HIGH PRIORITY: Replace problematic dependencies immediately")
        
        if summary['review_count'] > 0:
            report.append("🟡 MEDIUM PRIORITY: Review copyleft licenses with legal team")
        
        if summary['unknown_count'] > 0:
            report.append("🟢 LOW PRIORITY: Investigate unknown licenses")
        
        if summary['compliance_score'] >= 90:
            report.append("✅ Overall compliance is excellent!")
        elif summary['compliance_score'] >= 75:
            report.append("✅ Overall compliance is good")
        else:
            report.append("⚠️ Overall compliance needs improvement")
        
        return "\n".join(report)
    
    def save_results(self, output_dir: Path = None):
        """Save audit results to files"""
        if output_dir is None:
            output_dir = self.project_root
        
        # Save JSON report
        json_path = output_dir / "license_compliance_report.json"
        with open(json_path, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        # Save human-readable report
        txt_path = output_dir / "license_compliance_summary.txt"
        with open(txt_path, 'w') as f:
            f.write(self.generate_report())
        
        logger.info(f"License compliance reports saved to {output_dir}")

def main():
    """Main function to run license audit"""
    checker = LicenseChecker()
    results = checker.run_full_audit()
    
    print(checker.generate_report())
    checker.save_results()
    
    # Exit with non-zero code if problematic licenses found
    if results['summary']['problematic_count'] > 0:
        exit(1)

if __name__ == "__main__":
    main()
