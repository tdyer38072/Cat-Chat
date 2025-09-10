#!/usr/bin/env python3
"""
CAT CHAT Enhanced Enterprise API Routes
Purpose: REST API endpoints for enhanced enterprise brain features
Integration: Department management, external data, compliance, projects
"""

from flask import Blueprint, request, jsonify, current_app
import logging
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Create blueprint
enterprise_bp = Blueprint('enterprise_bp', __name__, url_prefix='/api/enterprise')

@enterprise_bp.route('/health', methods=['GET'])
def enterprise_health():
    """Get enhanced enterprise system health status"""
    try:
        from enhanced_enterprise_brain import get_enhanced_enterprise_brain
        
        company_id = request.args.get('company_id', 'default_company')
        brain = get_enhanced_enterprise_brain(company_id)
        
        return jsonify({
            'enterprise_status': 'active',
            'company_id': brain.company_id,
            'features': {
                'department_management': True,
                'external_data_integration': True,
                'compliance_management': True,
                'project_access_control': True,
                'advanced_analytics': True,
                'role_based_access': True
            },
            'statistics': {
                'total_departments': len(brain.department_configs),
                'total_users': len(brain.user_roles),
                'total_knowledge': len(brain.knowledge_entries),
                'external_sources': len(brain.external_data_sources),
                'compliance_rules': len(brain.compliance_rules),
                'active_projects': len(brain.active_projects)
            },
            'sync_status': {
                'sync_manager_active': brain.sync_manager_active,
                'sources_enabled': len([s for s in brain.external_data_sources.values() if s.sync_enabled])
            },
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Enterprise health check failed: {e}")
        return jsonify({
            'enterprise_status': 'error',
            'error': str(e)
        }), 500

# === DEPARTMENT MANAGEMENT ===

@enterprise_bp.route('/departments', methods=['GET', 'POST'])
def manage_departments():
    """Get or create departments"""
    try:
        from enhanced_enterprise_brain import get_enhanced_enterprise_brain
        
        company_id = request.args.get('company_id', 'default_company')
        brain = get_enhanced_enterprise_brain(company_id)
        
        if request.method == 'GET':
            hierarchy = brain.get_department_hierarchy()
            return jsonify({
                'status': 'success',
                'department_hierarchy': hierarchy,
                'departments': [
                    {
                        'department_id': dept_id,
                        'department_name': dept.department_name,
                        'parent_department': dept.parent_department,
                        'data_classification_level': dept.data_classification_level,
                        'external_sources': len(dept.external_data_sources),
                        'compliance_requirements': dept.compliance_requirements
                    }
                    for dept_id, dept in brain.department_configs.items()
                ]
            })
        
        elif request.method == 'POST':
            data = request.get_json()
            
            required_fields = ['department_id', 'department_name']
            if not all(field in data for field in required_fields):
                return jsonify({
                    'error': 'Missing required fields',
                    'required': required_fields
                }), 400
            
            success = brain.create_department(
                department_id=data['department_id'],
                department_name=data['department_name'],
                parent_department=data.get('parent_department'),
                data_classification_level=data.get('data_classification_level', 2)
            )
            
            if success:
                return jsonify({
                    'status': 'department_created',
                    'department_id': data['department_id'],
                    'department_name': data['department_name']
                })
            else:
                return jsonify({
                    'error': 'Failed to create department'
                }), 400
                
    except Exception as e:
        logger.error(f"Department management failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@enterprise_bp.route('/departments/<department_id>/sharing', methods=['GET', 'POST'])
def manage_department_sharing(department_id: str):
    """Get or configure department knowledge sharing rules"""
    try:
        from enhanced_enterprise_brain import get_enhanced_enterprise_brain
        
        company_id = request.args.get('company_id', 'default_company')
        brain = get_enhanced_enterprise_brain(company_id)
        
        if department_id not in brain.department_configs:
            return jsonify({
                'error': f'Department {department_id} not found'
            }), 404
        
        if request.method == 'GET':
            dept = brain.department_configs[department_id]
            return jsonify({
                'status': 'success',
                'department_id': department_id,
                'department_name': dept.department_name,
                'sharing_rules': dept.knowledge_sharing_rules,
                'available_departments': [
                    {'id': did, 'name': d.department_name}
                    for did, d in brain.department_configs.items()
                    if did != department_id
                ]
            })
        
        elif request.method == 'POST':
            data = request.get_json()
            sharing_rules = data.get('sharing_rules', {})
            
            success = brain.configure_department_sharing(department_id, sharing_rules)
            
            if success:
                return jsonify({
                    'status': 'sharing_rules_updated',
                    'department_id': department_id,
                    'sharing_rules': sharing_rules
                })
            else:
                return jsonify({
                    'error': 'Failed to update sharing rules'
                }), 400
                
    except Exception as e:
        logger.error(f"Department sharing management failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

# === EXTERNAL DATA INTEGRATION ===

@enterprise_bp.route('/external-sources', methods=['GET', 'POST'])
def manage_external_sources():
    """Get or add external data sources"""
    try:
        from enhanced_enterprise_brain import get_enhanced_enterprise_brain, ExternalDataSource
        
        company_id = request.args.get('company_id', 'default_company')
        brain = get_enhanced_enterprise_brain(company_id)
        
        if request.method == 'GET':
            sources = []
            for source_id, source in brain.external_data_sources.items():
                hours_since_sync = (datetime.now().timestamp() - source.last_sync) / 3600
                sources.append({
                    'source_id': source.source_id,
                    'source_name': source.source_name,
                    'source_type': source.source_type,
                    'sync_enabled': source.sync_enabled,
                    'sync_frequency': source.sync_frequency,
                    'hours_since_last_sync': round(hours_since_sync, 1),
                    'data_classification': source.data_classification,
                    'authorized_departments': list(source.access_permissions.keys())
                })
            
            return jsonify({
                'status': 'success',
                'external_sources': sources,
                'total_sources': len(sources),
                'sync_manager_active': brain.sync_manager_active
            })
        
        elif request.method == 'POST':
            data = request.get_json()
            
            required_fields = ['source_id', 'source_name', 'source_type', 'connection_config']
            if not all(field in data for field in required_fields):
                return jsonify({
                    'error': 'Missing required fields',
                    'required': required_fields
                }), 400
            
            # Create external data source
            source = ExternalDataSource(
                source_id=data['source_id'],
                source_name=data['source_name'],
                source_type=data['source_type'],
                connection_config=data['connection_config'],
                access_permissions=data.get('access_permissions', {}),
                data_classification=data.get('data_classification', 2),
                sync_frequency=data.get('sync_frequency', 'daily'),
                sync_enabled=data.get('sync_enabled', True)
            )
            
            success = brain.add_external_data_source(source)
            
            if success:
                return jsonify({
                    'status': 'external_source_added',
                    'source_id': source.source_id,
                    'source_name': source.source_name,
                    'sync_enabled': source.sync_enabled
                })
            else:
                return jsonify({
                    'error': 'Failed to add external data source'
                }), 400
                
    except Exception as e:
        logger.error(f"External sources management failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

@enterprise_bp.route('/external-sources/<source_id>/sync', methods=['POST'])
def sync_external_source(source_id: str):
    """Manually trigger sync for external data source"""
    try:
        from enhanced_enterprise_brain import get_enhanced_enterprise_brain
        
        company_id = request.args.get('company_id', 'default_company')
        brain = get_enhanced_enterprise_brain(company_id)
        
        data = request.get_json() or {}
        force_sync = data.get('force_sync', False)
        
        sync_result = brain.sync_external_data_source(source_id, force_sync)
        
        if 'error' in sync_result:
            return jsonify({
                'status': 'sync_failed',
                'sync_result': sync_result
            }), 400
        else:
            return jsonify({
                'status': 'sync_completed',
                'sync_result': sync_result
            })
            
    except Exception as e:
        logger.error(f"External source sync failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

# === COMPLIANCE MANAGEMENT ===

@enterprise_bp.route('/compliance/rules', methods=['GET', 'POST'])
def manage_compliance_rules():
    """Get or add compliance rules"""
    try:
        from enhanced_enterprise_brain import get_enhanced_enterprise_brain, ComplianceRule
        
        company_id = request.args.get('company_id', 'default_company')
        brain = get_enhanced_enterprise_brain(company_id)
        
        if request.method == 'GET':
            rules = []
            for rule_id, rule in brain.compliance_rules.items():
                rules.append({
                    'rule_id': rule.rule_id,
                    'rule_name': rule.rule_name,
                    'rule_type': rule.rule_type,
                    'applicable_departments': rule.applicable_departments,
                    'data_retention_days': rule.data_retention_days,
                    'encryption_required': rule.encryption_required,
                    'audit_logging_required': rule.audit_logging_required
                })
            
            return jsonify({
                'status': 'success',
                'compliance_rules': rules,
                'total_rules': len(rules),
                'rule_types': list(set(rule.rule_type for rule in brain.compliance_rules.values()))
            })
        
        elif request.method == 'POST':
            data = request.get_json()
            
            required_fields = ['rule_id', 'rule_name', 'rule_type', 'applicable_departments']
            if not all(field in data for field in required_fields):
                return jsonify({
                    'error': 'Missing required fields',
                    'required': required_fields
                }), 400
            
            rule = ComplianceRule(
                rule_id=data['rule_id'],
                rule_name=data['rule_name'],
                rule_type=data['rule_type'],
                applicable_departments=data['applicable_departments'],
                data_retention_days=data.get('data_retention_days', 2555),  # 7 years default
                encryption_required=data.get('encryption_required', True),
                audit_logging_required=data.get('audit_logging_required', True),
                access_logging_required=data.get('access_logging_required', True)
            )
            
            success = brain.add_compliance_rule(rule)
            
            if success:
                return jsonify({
                    'status': 'compliance_rule_added',
                    'rule_id': rule.rule_id,
                    'rule_name': rule.rule_name,
                    'applicable_departments': rule.applicable_departments
                })
            else:
                return jsonify({
                    'error': 'Failed to add compliance rule'
                }), 400
                
    except Exception as e:
        logger.error(f"Compliance rules management failed: {e}")
        return jsonify({
            'error': str(e)
        }), 500

# Register error handlers
@enterprise_bp.errorhandler(404)
def enterprise_not_found(error):
    return jsonify({
        'error': 'Enterprise endpoint not found',
        'available_endpoints': [
            '/api/enterprise/health',
            '/api/enterprise/departments',
            '/api/enterprise/external-sources',
            '/api/enterprise/compliance/rules',
            '/api/enterprise/projects',
            '/api/enterprise/analytics',
            '/api/enterprise/search',
            '/api/enterprise/users'
        ]
    }), 404

@enterprise_bp.errorhandler(500)
def enterprise_internal_error(error):
    logger.error(f"Enterprise API internal error: {error}")
    return jsonify({
        'error': 'Internal enterprise error',
        'message': 'Check server logs for details'
    }), 500
