from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional
import os
import uuid
import shutil
from datetime import datetime
import jwt
from passlib.context import CryptContext
import chromadb
from ollama import chat

# 配置
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
UPLOAD_DIR = "uploads"
DB_DIR = "chroma_db"

# 初始化
app = FastAPI(title="AI 内网知识库", version="1.0.0")
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化 ChromaDB
chroma_client = chromadb.PersistentClient(path=DB_DIR)
collection = chroma_client.get_or_create_collection(name="documents")

# 确保上传目录存在
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ========== 数据模型 ==========

class UserCreate(BaseModel):
    username: str
    password: str
    is_admin: bool = False

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class Document(BaseModel):
    id: str
    filename: str
    filepath: str
    uploaded_at: datetime
    uploaded_by: str

class QueryRequest(BaseModel):
    query: str
    n_results: int = 3

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    context_docs: Optional[List[str]] = None

# ========== 工具函数 ==========

def create_access_token(data: dict):
    to_encode = data.copy()
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

# 简单的用户存储（生产环境请用数据库）
users_db = {
    "admin": {
        "username": "admin",
        "hashed_password": get_password_hash("admin123"),
        "is_admin": True
    }
}

# ========== API 路由 ==========

@app.post("/api/auth/register")
async def register(user: UserCreate):
    if user.username in users_db:
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    users_db[user.username] = {
        "username": user.username,
        "hashed_password": get_password_hash(user.password),
        "is_admin": user.is_admin
    }
    return {"message": "注册成功"}

@app.post("/api/auth/login", response_model=Token)
async def login(user: UserLogin):
    if user.username not in users_db:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    
    user_data = users_db[user.username]
    if not verify_password(user.password, user_data["hashed_password"]):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    
    access_token = create_access_token({"sub": user.username, "is_admin": user_data["is_admin"]})
    return {"access_token": access_token, "token_type": "bearer"}

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="无效 token")
        return username
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="无效 token")

@app.post("/api/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: str = Depends(get_current_user)
):
    file_id = str(uuid.uuid4())
    file_extension = os.path.splitext(file.filename)[1]
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}{file_extension}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # 提取文本内容用于向量存储
    text_content = extract_text_from_file(file_path, file_extension)
    
    # 存入 ChromaDB
    collection.add(
        documents=[text_content],
        metadatas=[{"filename": file.filename, "uploaded_by": current_user}],
        ids=[file_id]
    )
    
    return {
        "id": file_id,
        "filename": file.filename,
        "filepath": file_path,
        "uploaded_at": datetime.now(),
        "uploaded_by": current_user
    }

@app.get("/api/documents")
async def list_documents(current_user: str = Depends(get_current_user)):
    # 返回所有文档列表
    docs = collection.get(include=["metadatas"])
    return [
        {
            "id": doc["id"],
            "filename": doc["metadatas"]["filename"],
            "uploaded_by": doc["metadatas"]["uploaded_by"]
        }
        for doc in zip(docs["ids"], docs["metadatas"])
    ]

@app.get("/api/documents/{doc_id}")
async def get_document(doc_id: str, current_user: str = Depends(get_current_user)):
    doc = collection.get(ids=[doc_id], include=["metadatas"])
    if not doc["ids"]:
        raise HTTPException(status_code=404, detail="文档不存在")
    return {"id": doc_id, "metadata": doc["metadatas"]}

@app.post("/api/documents/search")
async def search_documents(
    query: QueryRequest,
    current_user: str = Depends(get_current_user)
):
    results = collection.query(
        query_texts=[query.query],
        n_results=query.n_results
    )
    return results

@app.post("/api/chat")
async def chat_with_ai(
    request: ChatRequest,
    current_user: str = Depends(get_current_user)
):
    # 如果有上下文文档，先检索相关内容
    context = ""
    if request.context_docs:
        search_results = collection.query(
            query_texts=[request.messages[-1].content],
            n_results=3
        )
        context = "\n\n参考文档:\n" + "\n".join(search_results["documents"][0])
    
    # 构建系统提示
    system_prompt = "你是一个企业知识库助手。请基于提供的文档内容回答问题。如果有参考文档，请优先使用文档中的信息。"
    
    # 调用 Ollama
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend([{"role": msg.role, "content": msg.content} for msg in request.messages])
    
    if context:
        messages[-1]["content"] += context
    
    response = chat(
        model="qwen2.5:7b",
        messages=messages
    )
    
    return {"response": response["message"]["content"]}

def extract_text_from_file(file_path: str, extension: str) -> str:
    """从文件中提取文本内容"""
    try:
        if extension in ['.txt', '.md']:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        elif extension == '.docx':
            from docx import Document
            doc = Document(file_path)
            return '\n'.join([para.text for para in doc.paragraphs])
        elif extension == '.pdf':
            import PyPDF2
            text = ""
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text()
            return text
        return ""
    except Exception as e:
        print(f"提取文本失败：{e}")
        return ""

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
