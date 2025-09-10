# CAT CHAT v3.0 API Reference

## Overview

CAT CHAT provides a comprehensive REST API for AI interactions, memory management, and system administration.

## Base URL

```
http://localhost:5000
```

## Authentication

Include your access token in requests:

```javascript
// Query parameter
GET /api/chat?access_token=your_token

// JSON body
POST /api/chat
{
  "access_token": "your_token",
  "message": "Hello"
}
```

## Core Endpoints

### Health & Status

#### GET /api/health
System health check

**Response:**
```javascript
{
  "status": "healthy",
  "ai_service": true,
  "memory_service": true,
  "timestamp": "2025-01-10T14:30:00Z"
}
```

#### GET /api/status
Detailed service status

**Response:**
```javascript
{
  "api_status": "active",
  "services": {
    "enhanced_memory": true,
    "ai_service": true,
    "openai_available": true,
    "claude_available": true
  },
  "features": {
    "chat": true,
    "memory": true,
    "themes": true,
    "personas": true
  }
}
```

### Chat API

#### POST /api/chat
Send message to AI

**Request:**
```javascript
{
  "message": "How can you help me?",
  "persona_id": "technical_assistant",
  "agent": "openai",
  "user_id": "user123",
  "use_memory": true,
  "max_tokens": 1000,
  "temperature": 0.7
}
```

**Response:**
```javascript
{
  "response": "I can help you with programming, analysis, and more!",
  "message": "I can help you with programming, analysis, and more!",
  "model_used": "gpt-4-turbo",
  "persona_id": "technical_assistant",
  "agent": "openai",
  "enhanced_context_used": true,
  "memory_stored": true,
  "conversation_id": "conv_1641832800_user123",
  "timestamp": "2025-01-10T14:30:00Z"
}
```

#### GET /api/chat/history
Get conversation history

**Parameters:**
- `user_id` (string): User identifier
- `limit` (int): Number of messages (default: 20)
- `hours` (int): Time range in hours (default: 24)
- `persona_id` (string): Filter by persona

**Response:**
```javascript
{
  "history": [
    {
      "content": "How can you help me?",
      "type": "user_input",
      "timestamp": 1641832800,
      "persona_id": "technical_assistant"
    }
  ],
  "count": 1,
  "user_id": "user123"
}
```

### Memory API

#### GET /api/memory/search
Search conversation memory

**Parameters:**
- `query` (string): Search query
- `limit` (int): Max results (default: 10)

**Response:**
```javascript
{
  "results": [
    {
      "content": "Previous conversation about...",
      "timestamp": 1641832800,
      "relevance_score": 0.95
    }
  ],
  "query": "search term",
  "count": 1
}
```

#### GET /api/memory/analytics
Memory system statistics

**Response:**
```javascript
{
  "basic_stats": {
    "memory_entries": 150,
    "personas_loaded": 5,
    "current_settings": {
      "tone": 5,
      "use_memory": true
    }
  },
  "feedback_stats": {
    "total_feedback": 45,
    "recent_trends": {
      "positive": 38,
      "negative": 7
    }
  }
}
```

### Personas API

#### GET /api/personas
Get available personas

**Response:**
```javascript
{
  "personas": {
    "technical_assistant": {
      "name": "Technical Assistant",
      "description": "Expert in programming and technical topics",
      "tone": "professional",
      "avatar": "🤖"
    },
    "creative_writer": {
      "name": "Creative Writer",
      "description": "Imaginative and artistic writing style",
      "tone": "creative",
      "avatar": "✍️"
    }
  }
}
```

### Themes API

#### GET /api/themes
Get available themes

**Response:**
```javascript
{
  "themes": [
    {
      "id": "neon_cyber",
      "name": "Neon Cyber",
      "category": "futuristic",
      "icon": "🌃",
      "primary_color": "#00ff88",
      "preview_url": "/themes/neon_cyber/preview.png"
    }
  ]
}
```

### Settings API

#### GET /api/settings
Get user settings

**Response:**
```javascript
{
  "tone": 5,
  "fluff_level": 3,
  "filter_level": 2,
  "use_memory": true,
  "theme": "neon_cyber",
  "default_persona": "technical_assistant"
}
```

#### POST /api/settings
Update user settings

**Request:**
```javascript
{
  "tone": 7,
  "theme": "professional_dark",
  "use_memory": true
}
```

### Feedback API

#### POST /api/feedback
Submit feedback on AI response

**Request:**
```javascript
{
  "message_id": "conv_1641832800_user123",
  "feedback": "positive",
  "user_query": "Original question",
  "ai_response": "AI's response",
  "topic": "programming"
}
```

## Error Handling

All endpoints return appropriate HTTP status codes:

- `200` - Success
- `400` - Bad Request (invalid parameters)
- `401` - Unauthorized (invalid token)
- `403` - Forbidden (insufficient permissions)
- `404` - Not Found
- `423` - Locked (memories locked, unlock required)
- `500` - Internal Server Error

**Error Response Format:**
```javascript
{
  "error": "error_code",
  "message": "Human readable error message",
  "details": {
    "field": "Additional error details"
  }
}
```

## Rate Limiting

- **Chat API**: 60 requests per minute
- **Memory API**: 100 requests per minute
- **Other APIs**: 120 requests per minute

## SDKs and Libraries

### JavaScript/Node.js

```javascript
const CatChat = require('cat-chat-sdk');

const client = new CatChat({
  baseUrl: 'http://localhost:5000',
  accessToken: 'your_token'
});

const response = await client.chat.send({
  message: 'Hello!',
  persona: 'technical_assistant'
});
```

### Python

```python
from cat_chat import CatChatClient

client = CatChatClient(
    base_url='http://localhost:5000',
    access_token='your_token'
)

response = client.chat.send(
    message='Hello!',
    persona='technical_assistant'
)
```

## Webhooks

CAT CHAT can send webhooks for certain events:

### Chat Completion
```javascript
POST your_webhook_url
{
  "event": "chat_completed",
  "data": {
    "user_id": "user123",
    "message": "User's message",
    "response": "AI's response",
    "timestamp": "2025-01-10T14:30:00Z"
  }
}
```

### Memory Milestone
```javascript
POST your_webhook_url
{
  "event": "memory_milestone",
  "data": {
    "user_id": "user123",
    "milestone": "1000_conversations",
    "count": 1000,
    "timestamp": "2025-01-10T14:30:00Z"
  }
}
```

## Examples

### Basic Chat
```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is Python?",
    "access_token": "your_token"
  }'
```

### Chat with Persona
```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Write a creative story",
    "persona_id": "creative_writer",
    "access_token": "your_token"
  }'
```

### Search Memory
```bash
curl "http://localhost:5000/api/memory/search?query=python%20tutorial&limit=5&access_token=your_token"
```

This API reference covers the core functionality. For advanced features like enterprise collaboration, plugin management, and custom integrations, see the extended documentation.
