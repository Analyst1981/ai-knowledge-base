<template>
  <div class="documents-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>文档列表</span>
          <el-button type="primary" @click="uploadDialogVisible = true">
            <el-icon><Upload /></el-icon>
            上传文档
          </el-button>
        </div>
      </template>
      
      <el-table :data="documents" style="width: 100%" v-loading="loading">
        <el-table-column prop="filename" label="文件名" />
        <el-table-column prop="uploaded_by" label="上传者" width="120" />
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button size="small" @click="viewDocument(scope.row)">预览</el-button>
            <el-button size="small" type="danger" @click="deleteDocument(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 上传对话框 -->
    <el-dialog v-model="uploadDialogVisible" title="上传文档" width="500px">
      <el-upload
        drag
        :auto-upload="true"
        :http-request="handleUpload"
        :show-file-list="false"
        accept=".docx,.pdf,.txt,.md"
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">
          拖拽文件到此处或 <em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            支持 .docx / .pdf / .txt / .md 格式
          </div>
        </template>
      </el-upload>
    </el-dialog>
    
    <!-- 搜索框 -->
    <el-card style="margin-top: 20px">
      <template #header>
        <span>文档搜索</span>
      </template>
      <el-input
        v-model="searchQuery"
        placeholder="输入关键词搜索文档内容"
        @keyup.enter="handleSearch"
        clearable
      >
        <template #append>
          <el-button @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
        </template>
      </el-input>
      
      <div v-if="searchResults && searchResults.length > 0" style="margin-top: 20px">
        <h4>搜索结果：</h4>
        <el-collapse>
          <el-collapse-item 
            v-for="(result, index) in searchResults" 
            :key="index" 
            :title="`结果 ${index + 1}`"
          >
            <p>{{ result }}</p>
          </el-collapse-item>
        </el-collapse>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const loading = ref(false)
const documents = ref([])
const uploadDialogVisible = ref(false)
const searchQuery = ref('')
const searchResults = ref([])

const getHeaders = () => {
  const token = localStorage.getItem('token')
  return { headers: { Authorization: `Bearer ${token}` } }
}

const loadDocuments = async () => {
  loading.value = true
  try {
    const response = await axios.get('http://localhost:8000/api/documents', getHeaders())
    documents.value = response.data
  } catch (error) {
    ElMessage.error('加载文档失败')
  } finally {
    loading.value = false
  }
}

const handleUpload = async (file) => {
  const formData = new FormData()
  formData.append('file', file.file)
  
  try {
    await axios.post('http://localhost:8000/api/documents/upload', formData, getHeaders())
    ElMessage.success('上传成功')
    uploadDialogVisible.value = false
    loadDocuments()
  } catch (error) {
    ElMessage.error('上传失败')
  }
}

const handleSearch = async () => {
  if (!searchQuery.value.trim()) return
  try {
    const response = await axios.post(
      'http://localhost:8000/api/documents/search',
      { query: searchQuery.value, n_results: 5 },
      getHeaders()
    )
    searchResults.value = response.data.documents?.[0] || []
  } catch (error) {
    ElMessage.error('搜索失败')
  }
}

const viewDocument = (doc) => {
  ElMessage.info('预览功能开发中')
}

const deleteDocument = async (doc) => {
  try {
    await axios.delete(`http://localhost:8000/api/documents/${doc.id}`, getHeaders())
    ElMessage.success('删除成功')
    loadDocuments()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

onMounted(() => {
  loadDocuments()
})
</script>

<style scoped>
.documents-page {
  max-width: 1200px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.el-icon--upload {
  font-size: 67px;
  color: #8c939d;
  margin: 40px 0 16px;
}
</style>
