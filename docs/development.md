# CAT CHAT v3.0 Development Guide

## Getting Started

### Prerequisites

- **Python 3.8+**: Required for backend
- **Node.js 16+**: Required for frontend
- **Git**: For version control
- **Code Editor**: VS Code recommended

### Development Environment Setup

1. **Clone the repository:**
```bash
git clone https://github.com/yourusername/cat-chat.git
cd cat-chat
```

2. **Backend setup:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.template .env
# Edit .env with your API keys
```

3. **Frontend setup:**
```bash
cd frontend
npm install
```

4. **Start development servers:**
```bash
# Terminal 1 - Backend
cd backend
python app_production_safe.py

# Terminal 2 - Frontend (optional for development)
cd frontend
npm run dev
```

## Project Structure

```
cat-chat/
├── backend/                 # Python Flask backend
│   ├── app_production_safe.py    # Main application
│   ├── services/           # Core services
│   │   ├── ai_service.py   # AI integration
│   │   └── memory_service.py    # Memory management
│   ├── api/               # REST API endpoints
│   ├── plugins/           # Plugin system
│   ├── tests/             # Test files
│   └── config/            # Configuration
├── frontend/              # React frontend
│   ├── src/               # Source code
│   ├── public/            # Static assets
│   └── dist/              # Built files (gitignored)
├── docs/                  # Documentation
└── scripts/               # Build/deployment scripts
```

## Backend Development

### Architecture Overview

CAT CHAT uses a modular Flask architecture with service layers:

```python
# app_production_safe.py
app = Flask(__name__)

# Service initialization with fallbacks
ai_service = get_ai_service()      # AI integration
memory_service = get_memory_service()  # Memory management

# Route registration
app.register_blueprint(chat_bp, url_prefix='/api')
app.register_blueprint(health_bp, url_prefix='/api')
```

### Adding New API Endpoints

1. **Create a new blueprint:**
```python
# api/my_feature_routes.py
from flask import Blueprint, request, jsonify

my_feature_bp = Blueprint('my_feature', __name__)

@my_feature_bp.route('/my-endpoint', methods=['POST'])
def my_endpoint():
    data = request.get_json()
    # Process the request
    return jsonify({"result": "success"})
```

2. **Register the blueprint:**
```python
# app_production_safe.py
try:
    from api.my_feature_routes import my_feature_bp
    app.register_blueprint(my_feature_bp, url_prefix='/api/my-feature')
    logger.info("✅ My feature routes registered")
except ImportError as e:
    logger.warning(f"⚠️ My feature routes not available: {e}")
```

### Service Development

Services provide core functionality with graceful fallbacks:

```python
# services/my_service.py
import logging

logger = logging.getLogger(__name__)

class MyService:
    def __init__(self):
        self.available = True
        self._initialize()
    
    def _initialize(self):
        try:
            # Initialize your service
            pass
        except Exception as e:
            logger.warning(f"Service initialization failed: {e}")
            self.available = False
    
    def process(self, data):
        if not self.available:
            return {"error": "Service unavailable"}
        
        try:
            # Process the data
            return {"result": "processed"}
        except Exception as e:
            logger.error(f"Processing failed: {e}")
            return {"error": str(e)}

# Global instance
_my_service = None

def get_my_service():
    global _my_service
    if _my_service is None:
        _my_service = MyService()
    return _my_service
```

### Memory System Integration

The memory system provides context and learning:

```python
# Using memory service
memory_service = current_app.config.get('ENHANCED_MEMORY')

if memory_service:
    # Get enhanced context
    enhanced_prompt = memory_service.get_enhanced_context(
        prompt=user_message,
        persona_id=persona_id,
        task_type="chat"
    )
    
    # Store conversation
    result = memory_service.add_conversation_turn(
        user_message=user_message,
        ai_response=ai_response,
        user_id=user_id,
        metadata={"feature": "my_feature"}
    )
```

## Frontend Development

### React Component Structure

```jsx
// src/components/MyComponent.jsx
import React, { useState, useEffect } from 'react';
import { apiCall } from '../api/client';

const MyComponent = () => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(false);

    const handleAction = async () => {
        setLoading(true);
        try {
            const response = await apiCall('/api/my-endpoint', {
                method: 'POST',
                data: { message: 'test' }
            });
            setData(response.data);
        } catch (error) {
            console.error('Action failed:', error);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="my-component">
            <button onClick={handleAction} disabled={loading}>
                {loading ? 'Processing...' : 'Do Action'}
            </button>
            {data && <div>{JSON.stringify(data)}</div>}
        </div>
    );
};

export default MyComponent;
```

### API Client

```javascript
// src/api/client.js
const API_BASE = process.env.REACT_APP_API_BASE || 'http://localhost:5000';

export const apiCall = async (endpoint, options = {}) => {
    const {
        method = 'GET',
        data = null,
        headers = {},
        ...fetchOptions
    } = options;

    const config = {
        method,
        headers: {
            'Content-Type': 'application/json',
            ...headers
        },
        ...fetchOptions
    };

    if (data) {
        config.body = JSON.stringify(data);
    }

    const response = await fetch(`${API_BASE}${endpoint}`, config);
    
    if (!response.ok) {
        throw new Error(`API call failed: ${response.status}`);
    }

    return response.json();
};
```

## Plugin Development

### Creating a Plugin

1. **Plugin structure:**
```python
# plugins/my_plugin.py
class MyPlugin:
    def __init__(self):
        self.name = "My Plugin"
        self.version = "1.0.0"
        self.description = "Does something useful"
    
    def execute(self, payload):
        """
        Main plugin execution method
        
        Args:
            payload (dict): Input data
            
        Returns:
            dict: Result with 'output' or 'error'
        """
        try:
            result = self.process(payload)
            return {"output": result}
        except Exception as e:
            return {"error": str(e)}
    
    def process(self, payload):
        # Your plugin logic here
        return f"Processed: {payload.get('input', '')}"

# Plugin registration
def get_plugin():
    return MyPlugin()
```

2. **Plugin configuration:**
```json
// plugins/plugin_config.json
{
    "my_plugin": {
        "name": "My Plugin",
        "enabled": true,
        "file": "my_plugin.py",
        "class": "MyPlugin",
        "capabilities": ["processing", "analysis"],
        "requirements": ["requests"]
    }
}
```

## Testing

### Backend Tests

```python
# tests/test_my_feature.py
import unittest
from app_production_safe import create_app

class TestMyFeature(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
    
    def tearDown(self):
        self.app_context.pop()
    
    def test_my_endpoint(self):
        response = self.client.post('/api/my-endpoint', 
            json={'message': 'test'})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('result', data)

if __name__ == '__main__':
    unittest.main()
```

### Running Tests

```bash
# Backend tests
cd backend
python -m pytest tests/

# Specific test
python tests/test_connection.py

# With coverage
python -m pytest tests/ --cov=.
```

## Debugging

### Backend Debugging

1. **Enable debug mode:**
```bash
# .env
DEBUG=true
```

2. **Use diagnostic tools:**
```bash
cd backend/tests
python diagnose_and_fix.py
python test_connection.py
```

3. **Check logs:**
```bash
tail -f backend/logs/catchat.log
```

### Frontend Debugging

1. **Development server:**
```bash
cd frontend
npm run dev
```

2. **Browser DevTools:**
- Network tab for API calls
- Console for JavaScript errors
- React DevTools extension

## Performance Optimization

### Backend Optimization

1. **Database optimization:**
```python
# Use efficient queries
memory_service.search_memories(query, limit=10)

# Cache frequently accessed data
@lru_cache(maxsize=100)
def get_persona(persona_id):
    return load_persona(persona_id)
```

2. **Async processing:**
```python
# Use async for I/O operations
import asyncio

async def process_multiple_requests(requests):
    tasks = [process_request(req) for req in requests]
    return await asyncio.gather(*tasks)
```

### Frontend Optimization

1. **Component optimization:**
```jsx
import React, { memo, useMemo, useCallback } from 'react';

const MyComponent = memo(({ data, onAction }) => {
    const processedData = useMemo(() => {
        return data.map(item => ({ ...item, processed: true }));
    }, [data]);

    const handleClick = useCallback((id) => {
        onAction(id);
    }, [onAction]);

    return (
        <div>
            {processedData.map(item => 
                <Item key={item.id} data={item} onClick={handleClick} />
            )}
        </div>
    );
});
```

## Deployment

### Development Deployment

```bash
# Start both services
cd backend && python app_production_safe.py &
cd frontend && npm run dev &
```

### Production Deployment

```bash
# Build frontend
cd frontend
npm run build

# Start production server
cd backend
python app_production_safe.py
```

### Docker Deployment

```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ .
COPY frontend/dist/ static/

CMD ["python", "app_production_safe.py"]
```

## Contributing Guidelines

1. **Fork the repository**
2. **Create a feature branch**
3. **Follow coding standards**
4. **Add tests for new features**
5. **Update documentation**
6. **Submit a pull request**

### Code Style

- **Python**: Follow PEP 8
- **JavaScript**: Use ESLint configuration
- **Comments**: Document complex logic
- **Naming**: Use descriptive names

### Commit Messages

```
feat: add new plugin system
fix: resolve memory leak in chat
docs: update API documentation
test: add unit tests for memory service
```

This guide covers the essential aspects of developing with CAT CHAT. For specific feature development, refer to the relevant documentation in the `docs/` folder.
