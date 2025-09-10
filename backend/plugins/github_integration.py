#!/usr/bin/env python3
"""
GitHub Integration Plugin for CAT CHAT
Full GitHub API integration with repository management
"""

import os
import logging
import requests
import json
import base64
from typing import Dict, Any, Optional, List
from pathlib import Path
import subprocess

logger = logging.getLogger(__name__)

class GitHubIntegration:
    """Complete GitHub API integration"""
    
    def __init__(self):
        self.name = "github"
        self.token = os.getenv('GITHUB_TOKEN')
        self.username = os.getenv('GITHUB_USERNAME')
        self.enabled = bool(self.token)
        self.base_url = "https://api.github.com"
        self.headers = {
            'Authorization': f'token {self.token}',
            'Accept': 'application/vnd.github.v3+json',
            'Content-Type': 'application/json'
        } if self.token else {}
        
        if self.enabled:
            logger.info("✅ GitHub integration enabled")
        else:
            logger.warning("⚠️ GitHub integration disabled - set GITHUB_TOKEN environment variable")
    
    def create_repository(self, repo_name: str, description: str = "", private: bool = True) -> Dict[str, Any]:
        """Create a new GitHub repository"""
        if not self.enabled:
            return {"error": "GitHub token not configured"}
        
        try:
            data = {
                "name": repo_name,
                "description": description,
                "private": private,
                "auto_init": True,
                "gitignore_template": "Python"
            }
            
            response = requests.post(
                f"{self.base_url}/user/repos",
                headers=self.headers,
                json=data
            )
            
            if response.status_code == 201:
                repo_data = response.json()
                logger.info(f"✅ Created repository: {repo_data['full_name']}")
                return {
                    "success": True,
                    "repository": repo_data,
                    "clone_url": repo_data['clone_url'],
                    "ssh_url": repo_data['ssh_url'],
                    "html_url": repo_data['html_url']
                }
            else:
                logger.error(f"Failed to create repository: {response.text}")
                return {"error": f"GitHub API error: {response.status_code}"}
                
        except Exception as e:
            logger.error(f"Repository creation failed: {e}")
            return {"error": str(e)}
    
    def upload_file(self, repo_name: str, file_path: str, content: str, 
                   commit_message: str = "Upload file via CAT CHAT") -> Dict[str, Any]:
        """Upload a single file to GitHub repository"""
        if not self.enabled:
            return {"error": "GitHub token not configured"}
        
        try:
            # Encode content to base64
            content_bytes = content.encode('utf-8')
            content_b64 = base64.b64encode(content_bytes).decode('utf-8')
            
            # Check if file exists (for updates)
            check_url = f"{self.base_url}/repos/{self.username}/{repo_name}/contents/{file_path}"
            check_response = requests.get(check_url, headers=self.headers)
            
            data = {
                "message": commit_message,
                "content": content_b64
            }
            
            # If file exists, we need the SHA for updates
            if check_response.status_code == 200:
                existing_file = check_response.json()
                data["sha"] = existing_file["sha"]
                logger.info(f"Updating existing file: {file_path}")
            else:
                logger.info(f"Creating new file: {file_path}")
            
            response = requests.put(check_url, headers=self.headers, json=data)
            
            if response.status_code in [200, 201]:
                result = response.json()
                logger.info(f"✅ Successfully uploaded: {file_path}")
                return {
                    "success": True,
                    "file": result,
                    "download_url": result['content']['download_url']
                }
            else:
                logger.error(f"Failed to upload file: {response.text}")
                return {"error": f"Upload failed: {response.status_code}"}
                
        except Exception as e:
            logger.error(f"File upload failed: {e}")
            return {"error": str(e)}
    
    def upload_directory(self, repo_name: str, local_dir: str, 
                        remote_path: str = "", ignore_patterns: List[str] = None) -> Dict[str, Any]:
        """Upload entire directory structure to GitHub"""
        if not self.enabled:
            return {"error": "GitHub token not configured"}
        
        ignore_patterns = ignore_patterns or [
            '__pycache__', '*.pyc', '.env', 'node_modules', 
            '.git', '*.log', 'venv', '.DS_Store'
        ]
        
        uploaded_files = []
        errors = []
        
        try:
            local_path = Path(local_dir)
            if not local_path.exists():
                return {"error": f"Directory not found: {local_dir}"}
            
            # Walk through directory
            for file_path in local_path.rglob('*'):
                if file_path.is_file():
                    # Check ignore patterns
                    if any(pattern in str(file_path) for pattern in ignore_patterns):
                        continue
                    
                    # Calculate relative path
                    rel_path = file_path.relative_to(local_path)
                    remote_file_path = f"{remote_path}/{rel_path}".strip('/')
                    
                    try:
                        # Read file content
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                        
                        # Upload file
                        result = self.upload_file(
                            repo_name, 
                            remote_file_path, 
                            content,
                            f"Upload {rel_path} via CAT CHAT"
                        )
                        
                        if result.get('success'):
                            uploaded_files.append(remote_file_path)
                        else:
                            errors.append(f"{remote_file_path}: {result.get('error')}")
                            
                    except Exception as e:
                        errors.append(f"{rel_path}: {str(e)}")
            
            return {
                "success": len(errors) == 0,
                "uploaded_files": uploaded_files,
                "errors": errors,
                "total_files": len(uploaded_files),
                "failed_files": len(errors)
            }
            
        except Exception as e:
            logger.error(f"Directory upload failed: {e}")
            return {"error": str(e)}
    
    def create_commit_from_changes(self, repo_name: str, changes: Dict[str, str], 
                                  commit_message: str = "Batch update via CAT CHAT") -> Dict[str, Any]:
        """Create a commit with multiple file changes"""
        if not self.enabled:
            return {"error": "GitHub token not configured"}
        
        try:
            # This is a simplified version - for production, you'd want to use the Git Data API
            results = []
            for file_path, content in changes.items():
                result = self.upload_file(repo_name, file_path, content, commit_message)
                results.append({
                    "file": file_path,
                    "success": result.get('success', False),
                    "error": result.get('error')
                })
            
            return {
                "success": all(r['success'] for r in results),
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Batch commit failed: {e}")
            return {"error": str(e)}
    
    def init_local_repo(self, local_path: str, repo_url: str) -> Dict[str, Any]:
        """Initialize local git repository and connect to GitHub"""
        try:
            local_path = Path(local_path)
            
            # Initialize git repo if not exists
            if not (local_path / '.git').exists():
                subprocess.run(['git', 'init'], cwd=local_path, check=True)
                logger.info("✅ Initialized local git repository")
            
            # Add remote origin
            try:
                subprocess.run(['git', 'remote', 'add', 'origin', repo_url], 
                             cwd=local_path, check=True)
                logger.info("✅ Added remote origin")
            except subprocess.CalledProcessError:
                # Remote might already exist
                subprocess.run(['git', 'remote', 'set-url', 'origin', repo_url], 
                             cwd=local_path, check=True)
                logger.info("✅ Updated remote origin")
            
            return {"success": True, "message": "Local repository initialized"}
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Git command failed: {e}")
            return {"error": f"Git command failed: {e}"}
        except Exception as e:
            logger.error(f"Local repo init failed: {e}")
            return {"error": str(e)}
    
    def get_repository_info(self, repo_name: str) -> Dict[str, Any]:
        """Get information about a repository"""
        if not self.enabled:
            return {"error": "GitHub token not configured"}
        
        try:
            response = requests.get(
                f"{self.base_url}/repos/{self.username}/{repo_name}",
                headers=self.headers
            )
            
            if response.status_code == 200:
                return {"success": True, "repository": response.json()}
            else:
                return {"error": f"Repository not found: {response.status_code}"}
                
        except Exception as e:
            return {"error": str(e)}
    
    def get_status(self) -> Dict[str, Any]:
        """Get GitHub integration status"""
        status = {
            "enabled": self.enabled,
            "token_configured": bool(self.token),
            "username": self.username or "Not set"
        }
        
        if self.enabled:
            try:
                # Test API access
                response = requests.get(f"{self.base_url}/user", headers=self.headers)
                if response.status_code == 200:
                    user_data = response.json()
                    status.update({
                        "api_access": True,
                        "user_info": {
                            "login": user_data.get('login'),
                            "name": user_data.get('name'),
                            "public_repos": user_data.get('public_repos'),
                            "private_repos": user_data.get('total_private_repos')
                        }
                    })
                else:
                    status["api_access"] = False
                    status["error"] = "Invalid token or API access denied"
            except Exception as e:
                status["api_access"] = False
                status["error"] = str(e)
        
        return status

# Create global instance
github_integration = GitHubIntegration()

# Plugin metadata
__version__ = "2.0.0"
__description__ = "Complete GitHub integration for repository management"
__author__ = "CAT CHAT Team"
