# AI 内网知识库 - 部署文档

## 一、环境准备

### 1.1 硬件要求

- **CPU**: Intel i5 及以上（建议 i7）
- **内存**: 16GB 及以上（建议 32GB）
- **硬盘**: 500GB SSD
- **GPU**（可选）: NVIDIA GTX 1060 及以上（用于加速模型推理）

### 1.2 软件要求

- **操作系统**: Windows 10/11
- **Python**: 3.10+
- **Node.js**: 18+
- **Ollama**: 最新版本

## 二、快速部署（开发环境）

### 2.1 安装 Ollama

1. 访问 https://ollama.com/download/windows
2. 下载并安装 Ollama
3. 打开命令行，拉取模型：

```bash
ollama pull qwen2.5:7b
```

### 2.2 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2.3 安装前端依赖

```bash
cd frontend
npm install
```

### 2.4 启动服务

**终端 1 - 启动后端:**
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**终端 2 - 启动前端:**
```bash
cd frontend
npm run dev
```

### 2.5 访问系统

浏览器打开：http://localhost:3000

默认管理员账号：
- 用户名：admin
- 密码：admin123

## 三、生产环境部署（Docker）

### 3.1 安装 Docker Desktop

1. 访问 https://www.docker.com/products/docker-desktop
2. 下载并安装 Docker Desktop for Windows
3. 启动 Docker Desktop

### 3.2 配置 GPU 支持（可选）

如果使用 NVIDIA GPU 加速：

1. 安装 NVIDIA Container Toolkit
2. 确保 Docker Desktop 启用 WSL2 后端

### 3.3 修改配置

编辑 `docker-compose.yml`，修改 `SECRET_KEY` 为随机字符串：

```yaml
environment:
  - SECRET_KEY=your-random-secret-key-here
```

### 3.4 启动服务

```bash
docker-compose up -d
```

### 3.5 查看日志

```bash
docker-compose logs -f
```

### 3.6 停止服务

```bash
docker-compose down
```

## 四、纯内网部署

### 4.1 离线安装 Ollama

1. 在有网络的机器下载 Ollama 安装包
2. 复制到内网机器安装
3. 下载模型文件（需要手动复制）

### 4.2 离线安装 Python 依赖

```bash
# 在外网机器
pip download -r requirements.txt -d ./packages

# 复制到内网机器
pip install --no-index --find-links=./packages -r requirements.txt
```

### 4.3 离线安装 Node.js 依赖

```bash
# 在外网机器
npm install --package-lock-only
npm ci --package-lock-only

# 复制 node_modules 目录到内网
```

## 五、常见问题

### Q1: Ollama 模型下载慢

**解决**: 使用镜像源或手动下载模型文件

### Q2: 内存不足

**解决**: 使用更小的模型，如 `qwen2.5:1.5b` 或 `qwen2.5:3b`

```bash
ollama pull qwen2.5:3b
```

然后修改 `backend/app/main.py` 中的模型名称。

### Q3: 文档解析失败

**解决**: 确保安装了所有依赖，检查文件编码

### Q4: 前端无法连接后端

**解决**: 检查 `vite.config.js` 中的代理配置，确保后端服务正常运行

## 六、系统维护

### 6.1 备份数据

```bash
# 备份文档
cp -r backend/uploads backup/uploads_$(date +%Y%m%d)

# 备份向量数据库
cp -r backend/chroma_db backup/chroma_db_$(date +%Y%m%d)
```

### 6.2 清理缓存

```bash
# 清理 ChromaDB 缓存
# 注意：这会删除所有向量索引，需要重新上传文档
```

### 6.3 日志查看

后端日志位于启动终端，或使用：

```bash
# Docker 部署
docker-compose logs backend
```

## 七、安全建议

1. **修改默认密码**: 首次登录后立即修改 admin 密码
2. **设置强 SECRET_KEY**: 使用随机字符串
3. **限制访问 IP**: 在防火墙中限制访问端口
4. **定期备份**: 定期备份文档和数据库
5. **内网隔离**: 确保系统仅在内网访问

---

**技术支持**: 查看项目 README.md 获取更多帮助
