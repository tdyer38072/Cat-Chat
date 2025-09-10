#!/usr/bin/env python3
"""
Enhanced GitHub Integration Plugin for CAT CHAT
Complete GitHub API integration with Claude conversation interface
Allows direct file pushing from Claude conversations to GitHub repositories
"""

import os
import logging
import requests
import json
import base64
import traceback
from typing import Dict, Any, Optional, List, Union
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

class EnhancedGitHubPlugin:
    """Enhanced GitHub plugin with Claude conversation interface"""
    
    def __init__(self):
        self.name = "github_enhanced"
        self.version = "2.1.0"
        self.description = "Complete GitHub integration with Claude conversation support"
        
        # Load GitHub configuration
        self.token = os.getenv('GITHUB_TOKEN') or os.getenv('GITHUB_ACCESS_TOKEN')
        self.username = os.getenv('GITHUB_USERNAME') or os.getenv('GITHUB_USER')
        self.default_repo = os.getenv('GITHUB_DEFAULT_REPO', 'catchat-exports')
        
        self.enabled = bool(self.token)
        self.base_url = "https://api.github.com"
        self.headers = {
            'Authorization': f'token {self.token}',
            'Accept': 'application/vnd.github.v3+json',
            'Content-Type': 'application/json',
            'User-Agent': 'CAT-CHAT-Enhanced-GitHub-Plugin/2.1.0'
        } if self.token else {}
        
        # GitHub operations log
        self.operations_log = []
        
        if self.enabled:
            logger.info("✅ Enhanced GitHub integration enabled")
            self._validate_github_access()
        else:
            logger.warning("⚠️ GitHub integration disabled - set GITHUB_TOKEN environment variable")
    
    def _validate_github_access(self):
        """Validate GitHub access and get user info"""
        try:
            response = requests.get(f"{self.base_url}/user", headers=self.headers, timeout=10)
            if response.status_code == 200:
                user_data = response.json()
                self.username = user_data.get('login', self.username)
                logger.info(f"✅ GitHub access validated for user: {self.username}")
                return True
            else:
                logger.error(f"❌ GitHub access validation failed: {response.status_code}")
                self.enabled = False
                return False
        except Exception as e:
            logger.error(f"❌ GitHub access validation error: {e}")
            self.enabled = False
            return False
    
    def process(self, task_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Main plugin processor for different GitHub operations"""
        if not self.enabled:
            return {
                "status": "error",
                "error": "GitHub integration not configured. Set GITHUB_TOKEN environment variable.",
                "plugin": "github_enhanced",
                "setup_instructions": "Add GITHUB_TOKEN to your .env file"
            }
        
        try:
            # Route to appropriate handler
            handlers = {
                'push_file': self._handle_push_file,
                'push_files': self._handle_push_files,
                'push_project': self._handle_push_project,
                'create_repo': self._handle_create_repo,
                'get_repo_info': self._handle_get_repo_info,
                'list_repos': self._handle_list_repos,
                'create_gist': self._handle_create_gist,
                'get_status': self._handle_get_status,
                'test_connection': self._handle_test_connection
            }
            
            handler = handlers.get(task_type)
            if not handler:
                return {
                    "status": "error",
                    "error": f"Unknown task type: {task_type}",
                    "available_tasks": list(handlers.keys()),
                    "plugin": "github_enhanced"
                }
            
            result = handler(payload)
            
            # Log operation
            self._log_operation(task_type, payload, result)
            
            return result
            
        except Exception as e:
            error_msg = f"GitHub plugin error: {str(e)}"
            logger.error(f"{error_msg}\n{traceback.format_exc()}")
            return {
                "status": "error",
                "error": error_msg,
                "plugin": "github_enhanced",
                "traceback": traceback.format_exc()
            }
    
    def _handle_test_connection(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Test GitHub connection and return status"""
        try:
            response = requests.get(f"{self.base_url}/user", headers=self.headers, timeout=10)
            if response.status_code == 200:
                user_data = response.json()
                return {
                    "status": "success",
                    "message": "✅ GitHub connection successful!",
                    "user": {
                        "login": user_data.get('login'),
                        "name": user_data.get('name'),
                        "public_repos": user_data.get('public_repos'),
                        "private_repos": user_data.get('total_private_repos')
                    },
                    "plugin": "github_enhanced"
                }
            else:
                return {
                    "status": "error",
                    "error": f"GitHub API returned {response.status_code}",
                    "plugin": "github_enhanced"
                }
        except Exception as e:
            return {
                "status": "error", 
                "error": str(e),
                "plugin": "github_enhanced"
            }
    
    def _handle_push_file(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Push a single file to GitHub repository"""
        repo_name = payload.get('repository', self.default_repo)
        file_path = payload.get('file_path', payload.get('path'))
        content = payload.get('content', '')
        commit_message = payload.get('commit_message', f'Update {file_path} via CAT CHAT Claude Integration')
        branch = payload.get('branch', 'main')
        
        if not file_path:
            return {"status": "error", "error": "file_path is required", "plugin": "github_enhanced"}
        
        try:
            # Ensure repository exists
            repo_result = self._ensure_repository_exists(repo_name)
            if not repo_result.get('success'):
                return repo_result
            
            # Upload file
            result = self._upload_file_to_github(repo_name, file_path, content, commit_message, branch)
            
            if result.get('success'):
                return {
                    "status": "success",
                    "message": f"✅ File '{file_path}' pushed to {repo_name}",
                    "repository": repo_name,
                    "file_path": file_path,
                    "commit_sha": result.get('commit_sha'),
                    "html_url": f"https://github.com/{self.username}/{repo_name}/blob/{branch}/{file_path}",
                    "download_url": result.get('download_url'),
                    "plugin": "github_enhanced"
                }
            else:
                return {
                    "status": "error",
                    "error": result.get('error', 'Unknown error during file upload'),
                    "plugin": "github_enhanced"
                }
                
        except Exception as e:
            return {"status": "error", "error": str(e), "plugin": "github_enhanced"}
    
    def _handle_create_repo(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new GitHub repository"""
        repo_name = payload.get('name', payload.get('repository'))
        description = payload.get('description', f'Repository created via CAT CHAT Claude Integration on {datetime.now().strftime("%Y-%m-%d")}')
        private = payload.get('private', True)
        auto_init = payload.get('auto_init', True)
        
        if not repo_name:
            return {"status": "error", "error": "Repository name is required", "plugin": "github_enhanced"}
        
        try:
            data = {
                "name": repo_name,
                "description": description,
                "private": private,
                "auto_init": auto_init,
                "gitignore_template": "Python"
            }
            
            response = requests.post(
                f"{self.base_url}/user/repos",
                headers=self.headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 201:
                repo_data = response.json()
                return {
                    "status": "success",
                    "message": f"✅ Repository '{repo_name}' created successfully",
                    "repository": repo_data,
                    "clone_url": repo_data['clone_url'],
                    "ssh_url": repo_data['ssh_url'],
                    "html_url": repo_data['html_url'],
                    "plugin": "github_enhanced"
                }
            else:
                error_data = response.json() if response.content else {}
                return {
                    "status": "error",
                    "error": f"Failed to create repository: {error_data.get('message', response.text)}",
                    "plugin": "github_enhanced"
                }
                
        except Exception as e:
            return {"status": "error", "error": str(e), "plugin": "github_enhanced"}
    
    def _handle_get_status(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Get GitHub integration status"""
        try:
            status = {
                "enabled": self.enabled,
                "token_configured": bool(self.token),
                "username": self.username,
                "default_repository": self.default_repo,
                "api_base_url": self.base_url,
                "recent_operations": len(self.operations_log),
                "plugin": "github_enhanced"
            }
            
            if self.enabled:
                # Test API access
                response = requests.get(f"{self.base_url}/user", headers=self.headers, timeout=10)
                if response.status_code == 200:
                    user_data = response.json()
                    status.update({
                        "api_access": True,
                        "user_info": {
                            "login": user_data.get('login'),
                            "name": user_data.get('name'),
                            "public_repos": user_data.get('public_repos'),
                            "private_repos": user_data.get('total_private_repos'),
                            "avatar_url": user_data.get('avatar_url')
                        }
                    })
                    
                    # Get rate limit info
                    rate_limit = response.headers.get('X-RateLimit-Remaining')
                    if rate_limit:
                        status['rate_limit_remaining'] = int(rate_limit)
                else:
                    status["api_access"] = False
                    status["error"] = "Invalid token or API access denied"
            
            return {
                "status": "success",
                "github_status": status,
                "plugin": "github_enhanced"
            }
            
        except Exception as e:
            return {"status": "error", "error": str(e), "plugin": "github_enhanced"}
    
    def _upload_file_to_github(self, repo_name: str, file_path: str, content: str, 
                              commit_message: str, branch: str = "main") -> Dict[str, Any]:
        """Upload a single file to GitHub repository"""
        try:
            # Encode content to base64
            content_bytes = content.encode('utf-8')
            content_b64 = base64.b64encode(content_bytes).decode('utf-8')
            
            # Check if file exists (for updates)
            check_url = f"{self.base_url}/repos/{self.username}/{repo_name}/contents/{file_path}"
            check_response = requests.get(check_url, headers=self.headers, timeout=10)
            
            data = {
                "message": commit_message,
                "content": content_b64,
                "branch": branch
            }
            
            # If file exists, we need the SHA for updates
            if check_response.status_code == 200:
                existing_file = check_response.json()
                data["sha"] = existing_file["sha"]
            
            response = requests.put(check_url, headers=self.headers, json=data, timeout=30)
            
            if response.status_code in [200, 201]:
                result = response.json()
                return {
                    "success": True,
                    "commit_sha": result['commit']['sha'],
                    "download_url": result['content']['download_url']
                }
            else:
                return {
                    "success": False,
                    "error": f"Upload failed: {response.status_code} - {response.text}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _ensure_repository_exists(self, repo_name: str) -> Dict[str, Any]:
        """Ensure repository exists, create if it doesn't"""
        try:
            # Check if repo exists
            response = requests.get(
                f"{self.base_url}/repos/{self.username}/{repo_name}",
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return {"success": True, "message": "Repository exists"}
            elif response.status_code == 404:
                # Repository doesn't exist, create it
                create_result = self._handle_create_repo({
                    "name": repo_name,
                    "description": f"Auto-created repository via CAT CHAT Claude Integration",
                    "private": True
                })
                
                if create_result.get('status') == 'success':
                    return {"success": True, "message": "Repository created"}
                else:
                    return {"success": False, "error": create_result.get('error')}
            else:
                return {"success": False, "error": f"Repository check failed: {response.status_code}"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _log_operation(self, task_type: str, payload: Dict[str, Any], result: Dict[str, Any]):
        """Log GitHub operation for debugging and analytics"""
        try:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "task_type": task_type,
                "status": result.get('status'),
                "repository": payload.get('repository', self.default_repo),
                "success": result.get('status') == 'success',
                "error": result.get('error') if result.get('status') == 'error' else None
            }
            
            self.operations_log.append(log_entry)
            
            # Keep only last 100 operations
            if len(self.operations_log) > 100:
                self.operations_log = self.operations_log[-100:]
                
        except Exception as e:
            logger.error(f"Failed to log operation: {e}")
    
    # Additional convenience handlers...
    def _handle_list_repos(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """List user's repositories"""
        try:
            response = requests.get(
                f"{self.base_url}/user/repos",
                headers=self.headers,
                params={'per_page': payload.get('limit', 30)},
                timeout=15
            )
            
            if response.status_code == 200:
                repos = response.json()
                return {
                    "status": "success",
                    "repositories": [
                        {
                            "name": repo['name'],
                            "private": repo['private'],
                            "html_url": repo['html_url'],
                            "description": repo['description'],
                            "updated_at": repo['updated_at']
                        }
                        for repo in repos
                    ],
                    "total_count": len(repos),
                    "plugin": "github_enhanced"
                }
            else:
                return {"status": "error", "error": f"Failed to list repositories: {response.status_code}", "plugin": "github_enhanced"}
                
        except Exception as e:
            return {"status": "error", "error": str(e), "plugin": "github_enhanced"}

# Create plugin instance
github_enhanced = EnhancedGitHubPlugin()

# Plugin metadata for CAT CHAT
__version__ = "2.1.0"
__description__ = "Enhanced GitHub integration with Claude conversation support"
__author__ = "CAT CHAT Team"
__requirements__ = ["requests>=2.25.0"]

# Main plugin interface
def process(task_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Main plugin entry point"""
    return github_enhanced.process(task_type, payload)

# Convenience functions for easy testing
def push_file(repository: str, file_path: str, content: str, commit_message: str = None) -> Dict[str, Any]:
    """Push a single file to GitHub - Claude conversation friendly"""
    return process('push_file', {
        'repository': repository,
        'file_path': file_path,
        'content': content,
        'commit_message': commit_message or f'Update {file_path} via CAT CHAT Claude Integration'
    })

def test_connection() -> Dict[str, Any]:
    """Test GitHub connection"""
    return process('test_connection', {})

def get_status() -> Dict[str, Any]:
    """Get GitHub integration status"""
    return process('get_status', {})
