<template>
  <div class="chat-page">
    <el-card class="chat-card">
      <template #header>
        <span>AI 智能问答</span>
      </template>
      
      <div class="chat-container">
        <div class="messages-container" ref="messagesContainer">
          <div 
            v-for="(message, index) in messages" 
            :key="index" 
            :class="['message', message.role]"
          >
            <div class="message-avatar">
              <el-icon v-if="message.role === 'user'"><User /></el-icon>
              <el-icon v-else><Cpu /></el-icon>
            </div>
            <div class="message-content">
              <div v-html="renderMessage(message.content)"></div>
            </div>
          </div>
          
          <div v-if="loading" class="message ai">
            <div class="message-avatar">
              <el-icon><Cpu /></el-icon>
            </div>
            <div class="message-content">
              <el-skeleton :rows="3" animated />
            </div>
          </div>
        </div>
        
        <div class="input-container">
          <el-input
            v-model="inputMessage"
            type="textarea"
            :rows="3"
            placeholder="输入问题，按 Ctrl+Enter 发送..."
            @keydown.ctrl.enter="sendMessage"
            :disabled="loading"
          />
          <el-button 
            type="primary" 
            @click="sendMessage" 
            :loading="loading"
            style="margin-top: 10px; width: 100%"
          >
            发送
          </el-button>
        </div>
      </div>
    </el-card>
    
    <!-- 相关文档侧边栏 -->
    <el-card style="margin-top: 20px">
      <template #header>
        <span>参考文档</span>
      </template>
      <el-empty v-if="referenceDocs.length === 0" description="暂无参考文档" />
      <el-tag 
        v-for="(doc, index) in referenceDocs" 
        :key="index" 
        style="margin: 5px"
        closable
        @close="referenceDocs.splice(index, 1)"
      >
        {{ doc }}
      </el-tag>
    </el-card>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { marked } from 'marked'

const messages = ref([
  { role: 'assistant', content: '你好！我是企业知识库助手，可以基于上传的文档回答问题。请问有什么可以帮你的？' }
])
const inputMessage = ref('')
const loading = ref(false)
const referenceDocs = ref([])
const messagesContainer = ref(null)

const getHeaders = () => {
  const token = localStorage.getItem('token')
  return { headers: { Authorization: `Bearer ${token}` } }
}

const renderMessage = (content) => {
  return marked(content)
}

const scrollToBottom = async () => {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

const sendMessage = async () => {
  if (!inputMessage.value.trim() || loading.value) return
  
  const userMessage = inputMessage.value.trim()
  messages.value.push({ role: 'user', content: userMessage })
  inputMessage.value = ''
  loading.value = true
  await scrollToBottom()
  
  try {
    const response = await axios.post(
      'http://localhost:8000/api/chat',
      {
        messages: messages.value.filter(m => m.role !== 'system'),
        context_docs: referenceDocs.value.length > 0 ? referenceDocs.value : null
      },
      getHeaders()
    )
    
    messages.value.push({
      role: 'assistant',
      content: response.data.response
    })
  } catch (error) {
    ElMessage.error('AI 回答失败，请检查服务是否正常运行')
    messages.value.push({
      role: 'assistant',
      content: '抱歉，我遇到了一些问题，请稍后再试。'
    })
  } finally {
    loading.value = false
    await scrollToBottom()
  }
}
</script>

<style scoped>
.chat-page {
  max-width: 900px;
  margin: 0 auto;
}

.chat-card {
  height: calc(100vh - 200px);
  min-height: 500px;
}

.chat-container {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 20px;
}

.message {
  display: flex;
  margin-bottom: 20px;
  gap: 12px;
}

.message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background-color: #409EFF;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  flex-shrink: 0;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 8px;
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.message.user .message-content {
  background-color: #409EFF;
  color: #fff;
}

.input-container {
  padding: 10px;
  background-color: #fff;
  border-radius: 8px;
}

:deep(.message-content p) {
  margin: 8px 0;
}

:deep(.message-content pre) {
  background-color: #282c34;
  color: #abb2bf;
  padding: 12px;
  border-radius: 6px;
  overflow-x: auto;
}

:deep(.message-content code) {
  font-family: 'Consolas', 'Monaco', monospace;
}
</style>
