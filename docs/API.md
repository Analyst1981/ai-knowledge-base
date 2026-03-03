# API 文档

## 基础信息

- **Base URL**: `http://localhost:8000`
- **认证方式**: JWT Bearer Token
- **数据格式**: JSON

## 认证接口

### 1. 用户注册

**POST** `/api/auth/register`

**请求体:**
```json
{
  "username": "string",
  "password": "string",
  "is_admin": false
}
```

**响应:**
```json
{
  "message": "注册成功"
}
```

### 2. 用户登录

**POST** `/api/auth/login`

**请求体:**
```json
{
  "username": "string",
  "password": "string"
}
```

**响应:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

## 文档管理接口

### 3. 上传文档

**POST** `/api/documents/upload`

**Headers:**
```
Authorization: Bearer <token>
```

**请求体:** FormData
- `file`: 文件（支持 .docx, .pdf, .txt, .md）

**响应:**
```json
{
  "id": "uuid-string",
  "filename": "example.pdf",
  "filepath": "uploads/uuid.pdf",
  "uploaded_at": "2024-01-01T00:00:00",
  "uploaded_by": "username"
}
```

### 4. 获取文档列表

**GET** `/api/documents`

**Headers:**
```
Authorization: Bearer <token>
```

**响应:**
```json
[
  {
    "id": "uuid-string",
    "filename": "example.pdf",
    "uploaded_by": "username"
  }
]
```

### 5. 获取文档详情

**GET** `/api/documents/{doc_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**响应:**
```json
{
  "id": "uuid-string",
  "metadata": {
    "filename": "example.pdf",
    "uploaded_by": "username"
  }
}
```

### 6. 搜索文档

**POST** `/api/documents/search`

**Headers:**
```
Authorization: Bearer <token>
```

**请求体:**
```json
{
  "query": "搜索关键词",
  "n_results": 3
}
```

**响应:**
```json
{
  "documents": [["文档内容 1", "文档内容 2"]],
  "metadatas": [[{...}, {...}]],
  "distances": [[0.1, 0.2]]
}
```

## AI 问答接口

### 7. 智能问答

**POST** `/api/chat`

**Headers:**
```
Authorization: Bearer <token>
```

**请求体:**
```json
{
  "messages": [
    {"role": "user", "content": "问题内容"},
    {"role": "assistant", "content": "AI 回答"}
  ],
  "context_docs": ["可选的参考文档 ID 列表"]
}
```

**响应:**
```json
{
  "response": "AI 生成的回答内容"
}
```

## 健康检查

### 8. 健康检查

**GET** `/api/health`

**响应:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00"
}
```

## 错误码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未授权（token 无效或过期） |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

## 使用示例

### Python 示例

```python
import requests

# 登录
login_response = requests.post('http://localhost:8000/api/auth/login', json={
    'username': 'admin',
    'password': 'admin123'
})
token = login_response.json()['access_token']

headers = {'Authorization': f'Bearer {token}'}

# 上传文档
with open('document.pdf', 'rb') as f:
    files = {'file': f}
    upload_response = requests.post(
        'http://localhost:8000/api/documents/upload',
        files=files,
        headers=headers
    )

# AI 问答
chat_response = requests.post(
    'http://localhost:8000/api/chat',
    json={'messages': [{'role': 'user', 'content': '你好'}]},
    headers=headers
)
print(chat_response.json()['response'])
```

### JavaScript 示例

```javascript
const API_BASE = 'http://localhost:8000';

// 登录
async function login(username, password) {
  const response = await fetch(`${API_BASE}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password })
  });
  const data = await response.json();
  localStorage.setItem('token', data.access_token);
  return data.access_token;
}

// AI 问答
async function chat(messages) {
  const token = localStorage.getItem('token');
  const response = await fetch(`${API_BASE}/api/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({ messages })
  });
  const data = await response.json();
  return data.response;
}
```

---

**版本**: 1.0.0  
**最后更新**: 2024-01-01
