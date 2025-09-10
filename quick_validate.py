#!/usr/bin/env python3
"""
CAT CHAT v3.0 - Quick Validation Check
Purpose: Quick check of the most critical files for GitHub readiness
"""

import os
from pathlib import Path

def quick_validate():
    """Quick validation of critical components"""
    print("🔍 Quick Validation Check")
    print("=" * 40)
    
    critical_files = [
        ("Backend App", "backend/app_production_safe.py"),
        ("Environment Template", "backend/.env.template"),
        ("AI Service", "backend/services/ai_service.py"),
        ("Memory Service", "backend/services/memory_service.py"),
        ("Health API", "backend/api/health_routes.py"),
        ("Chat API", "backend/api/chat_routes.py"),
        ("Main README", "README.md"),
        (".gitignore", ".gitignore"),
        ("Dockerfile", "Dockerfile"),
        ("Docker Compose", "docker-compose.yml")
    ]
    
    missing = []
    present = []
    
    for name, file_path in critical_files:
        path = Path(file_path)
        if path.exists():
            present.append((name, file_path))
            print(f"✅ {name:<20} {file_path}")
        else:
            missing.append((name, file_path))
            print(f"❌ {name:<20} {file_path}")
    
    print("\n" + "=" * 40)
    print(f"📊 RESULTS: {len(present)}/{len(critical_files)} files present")
    
    if missing:
        print(f"\n❌ Missing {len(missing)} critical files:")
        for name, path in missing:
            print(f"   - {name}: {path}")
        return False
    else:
        print("\n✅ All critical files present!")
        print("✅ Ready for GitHub upload!")
        return True

def check_sensitive_files():
    """Check for sensitive files that shouldn't be in repo"""
    print("\n🔒 Sensitive Files Check")
    print("=" * 40)
    
    sensitive_files = [
        "backend/.env",
        "backend/memory.db",
        "backend/behavior.db",
        "backend/cat_chat.log"
    ]
    
    found_sensitive = []
    
    for file_path in sensitive_files:
        path = Path(file_path)
        if path.exists():
            found_sensitive.append(file_path)
            print(f"❌ Found: {file_path}")
        else:
            print(f"✅ Safe: {file_path} (not present)")
    
    if found_sensitive:
        print(f"\n❌ Found {len(found_sensitive)} sensitive files!")
        return False
    else:
        print("\n✅ No sensitive files found!")
        return True

def main():
    """Run quick validation"""
    print("🚀 CAT CHAT v3.0 - Quick Validation")
    print("=" * 50)
    
    files_ok = quick_validate()
    sensitive_ok = check_sensitive_files()
    
    print("\n" + "=" * 50)
    print("🎯 FINAL RESULT")
    print("=" * 50)
    
    if files_ok and sensitive_ok:
        print("🎉 VALIDATION PASSED!")
        print("✅ All critical files present")
        print("✅ No sensitive data exposed")
        print("✅ Ready for GitHub!")
        
        print("\n🚀 Next steps:")
        print("1. Run full validation: python validate_production.py")
        print("2. Test system: ULTIMATE_CAT_CHAT_LAUNCHER.bat")
        print("3. Upload to GitHub!")
        
        return True
    else:
        print("❌ VALIDATION FAILED")
        if not files_ok:
            print("❌ Missing critical files")
        if not sensitive_ok:
            print("❌ Sensitive files present")
        print("\n🔧 Fix issues and try again")
        return False

if __name__ == "__main__":
    success = main()
    input(f"\nPress Enter to exit... {'✅' if success else '❌'}")
