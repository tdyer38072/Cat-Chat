#!/usr/bin/env python3
"""
CAT CHAT Architecture Deprecation Script
Safely moves deprecated files to the deprecated_old_architecture directory
"""

import os
import shutil
from pathlib import Path
from datetime import datetime

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_info(message):
    print(f"{Colors.BLUE}ℹ️ {message}{Colors.ENDC}")

def print_success(message):
    print(f"{Colors.GREEN}✅ {message}{Colors.ENDC}")

def print_warning(message):
    print(f"{Colors.YELLOW}⚠️ {message}{Colors.ENDC}")

def print_error(message):
    print(f"{Colors.RED}❌ {message}{Colors.ENDC}")

def safe_move(src, dst, dry_run=True):
    """Safely move a file with backup"""
    src_path = Path(src)
    dst_path = Path(dst)
    
    if not src_path.exists():
        print_warning(f"Source file does not exist: {src}")
        return False
    
    if dst_path.exists():
        print_warning(f"Destination already exists: {dst}")
        return False
    
    try:
        if dry_run:
            print_info(f"Would move: {src} → {dst}")
            return True
        else:
            # Ensure destination directory exists
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src_path), str(dst_path))
            print_success(f"Moved: {src} → {dst}")
            return True
    except Exception as e:
        print_error(f"Failed to move {src}: {e}")
        return False

def main():
    """Main deprecation script"""
    print(f"{Colors.BOLD}🗂️ CAT CHAT Architecture Deprecation Script{Colors.ENDC}")
    print(f"Started at: {datetime.now().isoformat()}\n")
    
    # Base paths
    backend_dir = Path(".")
    deprecated_dir = backend_dir / "deprecated_old_architecture"
    
    # Create deprecated directory
    deprecated_dir.mkdir(exist_ok=True)
    print_success(f"Created deprecated directory: {deprecated_dir}")
    
    # Phase 1: Safe to deprecate immediately
    phase1_files = [
        "app.py",                      # Monolithic app → app_modular.py
        "app2.py",                     # Experimental version → app_modular.py
        "memory_routes.py",            # Old routes → api/memory_routes.py
        "plugin_routes.py",            # Old routes → api/plugin_routes.py
        "helperbot_routes.py",         # Helper routes → api/chat_routes.py
        "dynamic_learning_api.py",     # Learning → api/feedback_routes.py
        "semantic_memory_api.py",      # Semantic → api/memory_routes.py
        "performance_api.py",          # Performance → api/health_routes.py
        "enhanced_plugin_router.py",   # Router → api/plugin_routes.py
        "model_router.py",             # Model routing → services/ai_service.py
        "wake_up_fallback_system.py",  # Wake up → api/health_routes.py
        "update_delivery.py",          # Updates → distributed in blueprints
        "production_start.py",         # Starter → app_modular.py
    ]
    
    # Phase 2: Conditional deprecation (check dependencies first)
    phase2_files = [
        "plugin_router.py",            # If not used by bots/Lanes
        "advanced_memory_consolidation.py",  # If integrated into enhanced
        "advanced_optimizations.py",   # If integrated into enhanced
        "memory_dump_tool.py",         # If not actively used
        "persona_memory_integrator.py", # If integrated into enhanced
        "dynamic_semantic_learner.py", # If not used by enhanced memory
    ]
    
    # Check if this is a dry run
    import sys
    dry_run = "--execute" not in sys.argv
    
    if dry_run:
        print_warning("DRY RUN MODE - No files will actually be moved")
        print_info("Add --execute flag to actually move files")
        print()
    else:
        print_info("EXECUTION MODE - Files will be moved")
        print()
    
    # Process Phase 1 files
    print(f"{Colors.BOLD}📦 Phase 1: Safe to deprecate immediately{Colors.ENDC}")
    phase1_moved = 0
    phase1_total = len(phase1_files)
    
    for filename in phase1_files:
        src = backend_dir / filename
        dst = deprecated_dir / filename
        
        if safe_move(src, dst, dry_run):
            phase1_moved += 1
    
    print(f"\nPhase 1 Summary: {phase1_moved}/{phase1_total} files processed\n")
    
    # Process Phase 2 files (with warnings)
    print(f"{Colors.BOLD}📦 Phase 2: Conditional deprecation (check dependencies){Colors.ENDC}")
    print_warning("These files should be checked for dependencies before moving:")
    
    phase2_moved = 0
    phase2_total = len(phase2_files)
    
    for filename in phase2_files:
        src = backend_dir / filename
        dst = deprecated_dir / filename
        
        if src.exists():
            print_warning(f"Review before moving: {filename}")
            # Don't auto-move Phase 2 files in this script
            if not dry_run:
                print_info(f"Skipping {filename} - manual review required")
        else:
            print_info(f"File not found (already moved?): {filename}")
    
    print(f"\nPhase 2 Summary: Manual review required for {phase2_total} files\n")
    
    # Create index file in deprecated directory
    index_content = f"""# Deprecated Files Index
Created: {datetime.now().isoformat()}

## Files moved to this directory:

### Phase 1 - Replaced by Modular Architecture:
"""
    
    for filename in phase1_files:
        if (deprecated_dir / filename).exists() or dry_run:
            index_content += f"- {filename}\n"
    
    index_content += f"""
### Replacement Mapping:
- app.py, app2.py → app_modular.py
- memory_routes.py → api/memory_routes.py  
- plugin_routes.py → api/plugin_routes.py
- helperbot_routes.py → api/chat_routes.py
- dynamic_learning_api.py → api/feedback_routes.py
- semantic_memory_api.py → api/memory_routes.py
- performance_api.py → api/health_routes.py
- enhanced_plugin_router.py → api/plugin_routes.py
- model_router.py → services/ai_service.py
- wake_up_fallback_system.py → api/health_routes.py
- update_delivery.py → distributed in blueprints
- production_start.py → app_modular.py

## How to restore:
If you need to restore any file:
1. Copy the file back to the backend/ directory
2. Update any imports if necessary
3. Test functionality

## Safe to delete:
These files can be safely deleted after confirming the new architecture works correctly.
"""
    
    index_file = deprecated_dir / "README.md"
    
    if not dry_run:
        with open(index_file, 'w', encoding='utf-8') as f:
            f.write(index_content)
        print_success(f"Created index file: {index_file}")
    else:
        print_info(f"Would create index file: {index_file}")
    
    # Summary
    print(f"\n{Colors.BOLD}📊 Deprecation Summary{Colors.ENDC}")
    
    if dry_run:
        print_info("This was a dry run - no files were actually moved")
        print_info("To execute the deprecation, run: python deprecate_files.py --execute")
    else:
        print_success(f"Moved {phase1_moved} files to deprecated directory")
        print_warning(f"{phase2_total} files require manual review")
    
    print(f"\nDeprecated files location: {deprecated_dir}")
    print(f"Documentation: DEPRECATION_PLAN.md")
    
    # Next steps
    print(f"\n{Colors.BOLD}🎯 Next Steps:{Colors.ENDC}")
    print("1. Test the modular architecture: python test_modular.py")
    print("2. Verify all functionality works correctly")
    print("3. Review Phase 2 files for dependencies")
    print("4. Update any remaining imports")
    print("5. Clean up and archive deprecated files")
    
    return phase1_moved > 0

if __name__ == "__main__":
    main()
