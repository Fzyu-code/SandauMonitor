<template>
  <div class="knowledge-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索标题或关键词"
            style="width: 300px; margin-right: 10px"
            @keyup.enter="handleSearch"
          >
            <template #append>
              <el-button :icon="Search" @click="handleSearch" />
            </template>
          </el-input>
          <el-button type="primary" :icon="Plus" @click="handleAdd">
            新增
          </el-button>
        </div>
      </template>

      <el-table
        :data="knowledgeList"
        style="width: 100%"
        @row-click="handleRowClick"
        row-class-name="clickable-row"
      >
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="title" label="标题" min-width="150" />
        <el-table-column prop="keywords" label="关键词" min-width="150" />
        <el-table-column prop="solution" label="解决方案" min-width="200">
          <template #default="{ row }">
            {{ row.solution?.substring(0, 50) }}{{ row.solution?.length > 50 ? '...' : '' }}
          </template>
        </el-table-column>
        <el-table-column v-if="userStore.isAdmin" label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click.stop="handleEdit(row)">
              编辑
            </el-button>
            <el-button type="danger" link @click.stop="handleDelete(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        style="margin-top: 20px; text-align: right"
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.size"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </el-card>

    <!-- 详情查看弹窗 -->
    <el-dialog v-model="detailVisible" title="知识库详情" width="600px">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="标题">
          {{ currentDetail.title }}
        </el-descriptions-item>
        <el-descriptions-item label="关键词">
          <el-tag
            v-for="kw in (currentDetail.keywords || '').split(',')"
            :key="kw"
            style="margin-right: 6px"
          >
            {{ kw.trim() }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="解决方案">
          <div style="white-space: pre-wrap; line-height: 1.8">{{ currentDetail.solution }}</div>
        </el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button v-if="userStore.isAdmin" type="primary" @click="handleEditFromDetail">
          编辑
        </el-button>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑知识库' : '新增知识库'"
      width="600px"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入标题" />
        </el-form-item>
        <el-form-item label="关键词" prop="keywords">
          <el-input
            v-model="form.keywords"
            placeholder="请输入关键词，多个用逗号分隔"
          />
        </el-form-item>
        <el-form-item label="解决方案" prop="solution">
          <el-input
            v-model="form.solution"
            type="textarea"
            :rows="6"
            placeholder="请输入解决方案"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import {
  getKnowledgeList,
  createKnowledge,
  updateKnowledge,
  deleteKnowledge
} from '@/api/knowledge'

const userStore = useUserStore()

const knowledgeList = ref([])
const searchKeyword = ref('')
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)

const detailVisible = ref(false)
const currentDetail = ref({})

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const form = reactive({
  id: null,
  title: '',
  keywords: '',
  solution: ''
})

const rules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  solution: [{ required: true, message: '请输入解决方案', trigger: 'blur' }]
}

const fetchKnowledge = async () => {
  try {
    const res = await getKnowledgeList({
      page: pagination.page,
      size: pagination.size,
      keyword: searchKeyword.value
    })
    knowledgeList.value = res.items
    pagination.total = res.total
  } catch (error) {
    console.error(error)
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchKnowledge()
}

const handleRowClick = (row) => {
  currentDetail.value = row
  detailVisible.value = true
}

const handleEditFromDetail = () => {
  detailVisible.value = false
  handleEdit(currentDetail.value)
}

const handleAdd = () => {
  isEdit.value = false
  form.id = null
  form.title = ''
  form.keywords = ''
  form.solution = ''
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  form.id = row.id
  form.title = row.title
  form.keywords = row.keywords || ''
  form.solution = row.solution || ''
  dialogVisible.value = true
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除这条知识库吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await deleteKnowledge(row.id)
    ElMessage.success('删除成功')
    fetchKnowledge()
  } catch (error) {
    if (error !== 'cancel') {
      console.error(error)
    }
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (isEdit.value) {
          await updateKnowledge(form.id, form)
          ElMessage.success('更新成功')
        } else {
          await createKnowledge(form)
          ElMessage.success('新增成功')
        }
        dialogVisible.value = false
        fetchKnowledge()
      } catch (error) {
        console.error(error)
      }
    }
  })
}

const handleSizeChange = (size) => {
  pagination.size = size
  fetchKnowledge()
}

const handleCurrentChange = (page) => {
  pagination.page = page
  fetchKnowledge()
}

onMounted(() => {
  fetchKnowledge()
})
</script>

<style scoped>
.knowledge-container {
  padding: 20px;
}

.card-header {
  display: flex;
  align-items: center;
}
</style>

<style>
.clickable-row {
  cursor: pointer;
}
.clickable-row:hover > td {
  background-color: #f0f7ff !important;
}
</style>
