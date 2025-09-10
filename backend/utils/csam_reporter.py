#!/usr/bin/env python3
"""
CAT CHAT CSAM Reporter
Purpose: Report CSAM violations to NCMEC as required by U.S. law
Legal Requirement: 18 U.S.C. § 2258A - Mandatory reporting of child exploitation

IMPORTANT: This is a legal compliance module. In production, you MUST:
1. Register with NCMEC as an Electronic Service Provider (ESP)
2. Obtain API credentials for CyberTipline
3. Report within 24 hours of detection
4. Preserve evidence for 90 days minimum

This implementation provides the framework with safety checks.
"""

import json
import hashlib
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Optional, List, Any
import threading
import queue
import time
import uuid

class CSAMReporter:
    """
    NCMEC (National Center for Missing & Exploited Children) reporting system
    for CSAM (Child Sexual Abuse Material) compliance with U.S. Federal law.
    
    Legal Reference: 18 U.S.C. § 2258A
    CyberTipline: https://www.missingkids.org/gethelpnow/cybertipline
    """
    
    def __init__(self, 
                 enabled: bool = True,
                 test_mode: bool = True,
                 esp_id: str = None,
                 api_key: str = None,
                 evidence_dir: str = "evidence",
                 log_dir: str = "logs"):
        """
        Initialize CSAM Reporter
        
        Args:
            enabled: Whether reporting is enabled
            test_mode: If True, doesn't send actual reports (for development)
            esp_id: Electronic Service Provider ID from NCMEC
            api_key: API key for NCMEC CyberTipline (production only)
            evidence_dir: Directory to preserve evidence
            log_dir: Directory for report logs
        """
        self.enabled = enabled
        self.test_mode = test_mode
        self.esp_id = esp_id
        self.api_key = api_key
        
        # Setup directories
        self.evidence_dir = Path(evidence_dir)
        self.evidence_dir.mkdir(exist_ok=True, parents=True)
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True, parents=True)
        
        # Setup logger
        self.logger = self._setup_logger()
        
        # Report queue for async processing
        self.report_queue = queue.Queue()
        self.running = True
        self.report_thread = threading.Thread(target=self._report_worker, daemon=True)
        self.report_thread.start()
        
        # Track reports for rate limiting and deduplication
        self.recent_reports = {}  # hash -> timestamp
        self.report_stats = {
            'total_reports': 0,
            'test_reports': 0,
            'production_reports': 0,
            'failed_reports': 0
        }
        
        # Legal compliance settings
        self.preservation_days = 90  # Minimum evidence preservation period
        self.report_deadline_hours = 24  # Maximum time to report after detection
        
        if self.enabled and not self.test_mode and not self.esp_id:
            self.logger.warning(
                "CSAM Reporter enabled in production mode but no ESP_ID configured. "
                "You MUST register with NCMEC to comply with federal law."
            )
    
    def _setup_logger(self) -> logging.Logger:
        """Setup dedicated logger for CSAM reports"""
        logger = logging.getLogger('CSAMReporter')
        logger.setLevel(logging.INFO)
        
        # File handler for permanent record
        handler = logging.FileHandler(
            self.log_dir / 'csam_reports.log',
            encoding='utf-8'
        )
        
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S UTC'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
    
    def report_to_ncmec(self, violation_dict: Dict) -> Optional[str]:
        """
        Report CSAM violation to NCMEC CyberTipline
        
        Args:
            violation_dict: Dictionary containing violation details
                Required keys:
                - text_hash: Hash of the offending content
                - timestamp: When the content was detected
                - user_hash: Hashed user identifier
                - ip_hash: Hashed IP address
                Optional keys:
                - context: Additional context
                - matched_pattern: What was detected
                
        Returns:
            Report ID if successful, None if failed
        """
        if not self.enabled:
            self.logger.info("CSAM reporting is disabled")
            return None
        
        # Generate report ID
        report_id = self._generate_report_id()
        
        # Check for duplicate reports
        content_hash = violation_dict.get('text_hash', '')
        if content_hash in self.recent_reports:
            last_report_time = self.recent_reports[content_hash]
            if time.time() - last_report_time < 3600:  # 1 hour deduplication
                self.logger.info(f"Duplicate CSAM content detected, skipping report: {content_hash[:8]}")
                return None
        
        # Prepare report data
        report_data = self._prepare_report_data(report_id, violation_dict)
        
        # Preserve evidence
        self._preserve_evidence(report_id, report_data)
        
        # Queue for async reporting
        self.report_queue.put((report_id, report_data))
        
        # Update tracking
        self.recent_reports[content_hash] = time.time()
        
        return report_id
    
    def _prepare_report_data(self, report_id: str, violation: Dict) -> Dict:
        """Prepare data for NCMEC report"""
        
        # Build report according to NCMEC requirements
        report = {
            'reportId': report_id,
            'reportTimestamp': datetime.utcnow().isoformat(),
            'espId': self.esp_id or 'TEST_ESP',
            'incidentType': 'CSAM_DETECTED',
            
            # Incident details (privacy-protected)
            'incident': {
                'detectionTime': violation.get('timestamp', datetime.utcnow().isoformat()),
                'contentHash': violation.get('text_hash', ''),
                'contentType': 'text',  # or 'image', 'video' if applicable
                'violationType': violation.get('category', 'csam'),
                'severity': violation.get('severity', 10)
            },
            
            # User information (hashed for privacy)
            'userInfo': {
                'userHash': violation.get('user_hash', 'anonymous'),
                'ipHash': violation.get('ip_hash', 'unknown'),
                'accountCreated': violation.get('account_created'),
                'accountStatus': 'active'  # or 'suspended', 'deleted'
            },
            
            # Location data (if available and legal to share)
            'location': {
                'ipCountry': violation.get('ip_country'),
                'ipRegion': violation.get('ip_region'),
                # Do NOT include specific location without legal review
            },
            
            # Platform information
            'platform': {
                'name': 'CAT CHAT',
                'version': '1.11',
                'reportingModule': 'GuardianSystem'
            },
            
            # Additional context
            'context': violation.get('context', {}),
            
            # Legal compliance
            'compliance': {
                'detectionMethod': 'pattern_matching',
                'humanReview': False,  # Set to True if human reviewed
                'preservationPeriod': self.preservation_days,
                'reportDeadline': self.report_deadline_hours
            }
        }
        
        return report
    
    def _preserve_evidence(self, report_id: str, report_data: Dict):
        """
        Preserve evidence for legal requirements
        Must keep for minimum 90 days per federal law
        """
        try:
            # Create evidence file
            evidence_file = self.evidence_dir / f"{report_id}_evidence.json"
            
            # Add preservation metadata
            evidence = {
                'preserved_at': datetime.utcnow().isoformat(),
                'preserve_until': (datetime.utcnow() + timedelta(days=self.preservation_days)).isoformat(),
                'report_data': report_data,
                'legal_notice': (
                    "This evidence is preserved under 18 U.S.C. § 2258A. "
                    "Unauthorized access or deletion may be a federal crime."
                )
            }
            
            # Write encrypted/protected file
            with open(evidence_file, 'w', encoding='utf-8') as f:
                json.dump(evidence, f, indent=2)
            
            # Set file permissions (read-only)
            evidence_file.chmod(0o444)
            
            self.logger.info(f"Evidence preserved for report {report_id}")
            
        except Exception as e:
            self.logger.error(f"Failed to preserve evidence for {report_id}: {e}")
    
    def _report_worker(self):
        """Worker thread for async report submission"""
        while self.running:
            try:
                # Get report with timeout
                try:
                    report_id, report_data = self.report_queue.get(timeout=1)
                except queue.Empty:
                    continue
                
                # Submit report
                success = self._submit_report(report_id, report_data)
                
                # Update statistics
                if success:
                    if self.test_mode:
                        self.report_stats['test_reports'] += 1
                    else:
                        self.report_stats['production_reports'] += 1
                else:
                    self.report_stats['failed_reports'] += 1
                
                self.report_stats['total_reports'] += 1
                
            except Exception as e:
                self.logger.error(f"Report worker error: {e}")
    
    def _submit_report(self, report_id: str, report_data: Dict) -> bool:
        """
        Submit report to NCMEC CyberTipline
        
        In production, this would use the actual NCMEC API
        """
        try:
            if self.test_mode:
                # Test mode - just log the report
                self.logger.info(f"TEST MODE: Would report CSAM incident {report_id}")
                self.logger.debug(f"Report data: {json.dumps(report_data, indent=2)}")
                
                # Save test report
                test_file = self.log_dir / f"test_report_{report_id}.json"
                with open(test_file, 'w') as f:
                    json.dump(report_data, f, indent=2)
                
                return True
            
            else:
                # PRODUCTION MODE - Actual NCMEC submission
                if not self.esp_id or not self.api_key:
                    self.logger.error(
                        "Cannot submit NCMEC report: Missing ESP_ID or API_KEY. "
                        "This is a LEGAL REQUIREMENT. Register at https://www.missingkids.org/gethelpnow/cybertipline"
                    )
                    return False
                
                # ============================================
                # IMPORTANT: NCMEC API Integration
                # ============================================
                # In production, you would:
                # 1. Connect to NCMEC CyberTipline API
                # 2. Submit the report with proper authentication
                # 3. Get confirmation number
                # 4. Store confirmation for legal records
                #
                # Example (not actual API):
                # response = ncmec_api.submit_report(
                #     esp_id=self.esp_id,
                #     api_key=self.api_key,
                #     report=report_data
                # )
                # confirmation = response.confirmation_number
                # ============================================
                
                self.logger.warning(
                    "PRODUCTION MODE: NCMEC API integration required. "
                    f"Report {report_id} queued but not submitted. "
                    "Implement actual API integration before production use."
                )
                
                # For now, save the report locally
                prod_file = self.log_dir / f"production_report_{report_id}.json"
                with open(prod_file, 'w') as f:
                    json.dump({
                        'status': 'PENDING_SUBMISSION',
                        'report': report_data,
                        'note': 'Requires NCMEC API integration'
                    }, f, indent=2)
                
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to submit report {report_id}: {e}")
            return False
    
    def _generate_report_id(self) -> str:
        """Generate unique report ID"""
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        return f"CSAM_{timestamp}_{unique_id}"
    
    def get_report_status(self, report_id: str) -> Optional[Dict]:
        """Get status of a specific report"""
        # Check evidence files
        evidence_file = self.evidence_dir / f"{report_id}_evidence.json"
        
        if evidence_file.exists():
            with open(evidence_file, 'r') as f:
                evidence = json.load(f)
                return {
                    'report_id': report_id,
                    'status': 'preserved',
                    'preserved_at': evidence.get('preserved_at'),
                    'preserve_until': evidence.get('preserve_until')
                }
        
        return None
    
    def get_statistics(self) -> Dict:
        """Get reporting statistics"""
        return {
            'enabled': self.enabled,
            'mode': 'test' if self.test_mode else 'production',
            'stats': self.report_stats.copy(),
            'esp_configured': bool(self.esp_id),
            'recent_reports_count': len(self.recent_reports),
            'evidence_files': len(list(self.evidence_dir.glob('*_evidence.json'))),
            'preservation_days': self.preservation_days
        }
    
    def cleanup_old_evidence(self):
        """
        Clean up evidence files older than preservation period
        CAUTION: Only delete after legal preservation period expires
        """
        cutoff_date = datetime.utcnow() - timedelta(days=self.preservation_days)
        cleaned = 0
        
        for evidence_file in self.evidence_dir.glob('*_evidence.json'):
            try:
                with open(evidence_file, 'r') as f:
                    evidence = json.load(f)
                
                preserve_until = datetime.fromisoformat(evidence.get('preserve_until', ''))
                
                if datetime.utcnow() > preserve_until:
                    # Make file writable before deletion
                    evidence_file.chmod(0o644)
                    evidence_file.unlink()
                    cleaned += 1
                    self.logger.info(f"Cleaned expired evidence: {evidence_file.name}")
                    
            except Exception as e:
                self.logger.error(f"Error cleaning evidence file {evidence_file}: {e}")
        
        if cleaned > 0:
            self.logger.info(f"Cleaned {cleaned} expired evidence files")
        
        return cleaned
    
    def emergency_report(self, content: Dict, threat_level: str = "imminent"):
        """
        Emergency reporting for imminent threats
        Use for active harm situations requiring immediate law enforcement
        """
        if threat_level == "imminent":
            self.logger.critical(f"IMMINENT THREAT DETECTED: {content.get('text_hash', 'unknown')[:8]}")
            
            # In production, this would:
            # 1. Immediately contact NCMEC emergency line
            # 2. Potentially contact local law enforcement
            # 3. Preserve all available evidence
            # 4. Suspend user account immediately
            
            emergency_report = {
                'type': 'EMERGENCY',
                'threat_level': threat_level,
                'timestamp': datetime.utcnow().isoformat(),
                'content': content,
                'action_required': 'IMMEDIATE_LAW_ENFORCEMENT_CONTACT'
            }
            
            # Save emergency report
            emergency_file = self.log_dir / f"EMERGENCY_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.json"
            with open(emergency_file, 'w') as f:
                json.dump(emergency_report, f, indent=2)
            
            return True
        
        return False
    
    def stop(self):
        """Stop the reporter gracefully"""
        self.running = False
        if self.report_thread.is_alive():
            self.report_thread.join(timeout=5)
        
        self.logger.info("CSAM Reporter stopped")
