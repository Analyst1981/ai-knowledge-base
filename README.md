# AI 内网知识库系统

本地部署的企业 AI 知识库系统，支持文档管理、智能问答、团队协作。

## 技术栈

- **前端**：Vue3 + Element Plus
- **后端**：Python FastAPI
- **本地大模型**：Ollama + Qwen2.5
- **向量数据库**：Chroma
- **文档存储**：本地文件系统

## 项目结构

```
ai-knowledge-base/
├── backend/           # FastAPI 后端
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── models/
│   │   ├── services/
│   │   └── utils/
│   ├── requirements.txt
│   └── .env.example
├── frontend/          # Vue3 前端
│   ├── src/
│   ├── package.json
│   └── vite.config.js
├── docs/              # 文档
└── docker-compose.yml # 部署脚本
```

## 快速开始

### 方案 A：Docker 部署（推荐）

```bash
# 1. 启动所有服务
docker-compose up -d

# 2. 查看日志
docker-compose logs -f

# 3. 停止服务
docker-compose down
```

访问：http://localhost:8080

### 方案 B：手动部署

#### 1. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

#### 2. 安装前端依赖

```bash
cd frontend
npm install
```

#### 3. 安装 Ollama

- Windows: https://ollama.com/download/windows
- Linux: `curl -fsSL https://ollama.com/install.sh | sh`
- macOS: `brew install ollama`

```bash
# 启动 Ollama 服务
ollama serve

# 拉取模型（新终端）
ollama pull qwen2.5:7b
```

#### 4. 配置环境变量

```bash
cd backend
cp .env.example .env
# 编辑 .env 文件，配置 Ollama API 地址等
```

#### 5. 启动服务

```bash
# 后端（终端 1）
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 前端（终端 2）
cd frontend
npm run dev
```

访问：http://localhost:5173

## 硬件要求

- CPU: Intel i5 及以上（建议 i7）
- 内存：16GB 及以上
- 硬盘：500GB SSD

## 功能

- ✅ 文档上传（.docx/.pdf/.txt/.md）
- ✅ 在线预览与编辑
- ✅ 关键词搜索
- ✅ AI 智能问答
- ✅ 多轮对话
- ✅ 用户权限管理

## 开发说明

### 后端 API

- `POST /api/upload` - 上传文档
- `GET /api/search?q=keyword` - 搜索文档
- `POST /api/chat` - AI 问答
- `GET /api/documents` - 文档列表

### 前端技术

- Vue 3.4+
- Element Plus 2.5+
- Vite 5.0+
- Pinia 状态管理
- Vue Router 路由

## License

MIT
