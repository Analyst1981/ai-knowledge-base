@echo off
echo ========================================
echo   AI 内网知识库 - 快速启动脚本
echo ========================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python 3.10+
    pause
    exit /b 1
)

REM 检查 Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Node.js，请先安装 Node.js 18+
    pause
    exit /b 1
)

REM 检查 Ollama
ollama --version >nul 2>&1
if errorlevel 1 (
    echo [警告] 未检测到 Ollama，AI 问答功能将不可用
    echo 请访问 https://ollama.com 下载安装
    echo.
)

echo [1/4] 启动后端服务...
cd backend
start "AI 知识库 - 后端" cmd /k "uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
cd ..

timeout /t 3 /nobreak >nul

echo [2/4] 启动前端服务...
cd frontend
start "AI 知识库 - 前端" cmd /k "npm run dev"
cd ..

echo.
echo ========================================
echo   服务启动中...
echo ========================================
echo.
echo 后端地址：http://localhost:8000
echo 前端地址：http://localhost:3000
echo.
echo 默认管理员账号:
echo   用户名：admin
echo   密码：admin123
echo.
echo 按任意键打开浏览器...
pause >nul

start http://localhost:3000

echo.
echo 启动完成！
echo.
