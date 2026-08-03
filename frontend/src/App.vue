<template>
  <el-config-provider :locale="zhCn">
    <div class="app-shell">
      <aside class="sidebar">
        <div class="brand">
          <div class="brand-mark">RA</div>
          <div>
            <h1>简历优化多 Agent</h1>
            <p>RAG 匹配与问答工作台</p>
          </div>
        </div>

        <el-menu class="side-menu" :default-active="activeSection">
          <el-menu-item index="overview" @click="scrollTo('overview')">
            <el-icon><DataAnalysis /></el-icon>
            <span>数据概览</span>
          </el-menu-item>
          <el-menu-item index="input" @click="scrollTo('input')">
            <el-icon><EditPen /></el-icon>
            <span>内容录入</span>
          </el-menu-item>
          <el-menu-item index="match" @click="scrollTo('match')">
            <el-icon><Connection /></el-icon>
            <span>匹配任务</span>
          </el-menu-item>
          <el-menu-item index="qa" @click="scrollTo('qa')">
            <el-icon><ChatLineRound /></el-icon>
            <span>知识问答</span>
          </el-menu-item>
        </el-menu>

        <div class="health-panel">
          <span class="health-dot" :class="{ online: healthStatus === 'ok' }" />
          <div>
            <strong>{{ healthText }}</strong>
            <small>后端 http://127.0.0.1:8010</small>
          </div>
        </div>
      </aside>

      <main class="workspace">
        <header class="topbar">
          <div>
            <p class="eyebrow">Resume RAG Console</p>
            <h2>从简历与 JD 到可追溯优化建议</h2>
          </div>
          <el-button :icon="Refresh" :loading="loading.refresh" @click="refreshAll">
            刷新数据
          </el-button>
        </header>

        <section id="overview" class="metric-grid">
          <div class="metric-card">
            <span>简历库</span>
            <strong>{{ resumes.length }}</strong>
            <small>已抽取技能与经验年限</small>
          </div>
          <div class="metric-card">
            <span>岗位 JD</span>
            <strong>{{ jobs.length }}</strong>
            <small>已结构化要求与关键词</small>
          </div>
          <div class="metric-card">
            <span>匹配任务</span>
            <strong>{{ tasks.length }}</strong>
            <small>{{ completedTasks }} 个任务已完成</small>
          </div>
          <div class="metric-card accent">
            <span>最佳匹配</span>
            <strong>{{ bestScoreText }}</strong>
            <small>{{ bestTask ? taskTitle(bestTask) : '创建任务后显示' }}</small>
          </div>
        </section>

        <section id="input" class="content-grid two-columns">
          <el-card class="panel-card" shadow="never">
            <template #header>
              <div class="panel-header">
                <div>
                  <h3>新增简历</h3>
                  <p>粘贴候选人经历，系统会抽取技能并写入知识库。</p>
                </div>
                <el-icon><Document /></el-icon>
              </div>
            </template>

            <el-form label-position="top" @submit.prevent>
              <el-form-item label="简历标题">
                <el-input v-model="resumeForm.title" maxlength="120" placeholder="例如：Python 后端工程师简历" />
              </el-form-item>
              <el-form-item label="简历正文">
                <el-input
                  v-model="resumeForm.raw_text"
                  type="textarea"
                  :autosize="{ minRows: 8, maxRows: 12 }"
                  maxlength="6000"
                  show-word-limit
                  placeholder="粘贴完整简历内容，至少 20 个字符"
                />
              </el-form-item>
              <el-button
                type="primary"
                :icon="Upload"
                :loading="loading.resume"
                @click="handleCreateResume"
              >
                保存简历
              </el-button>
            </el-form>
          </el-card>

          <el-card class="panel-card" shadow="never">
            <template #header>
              <div class="panel-header">
                <div>
                  <h3>新增 JD</h3>
                  <p>录入岗位描述，系统会解析要求并写入知识库。</p>
                </div>
                <el-icon><Briefcase /></el-icon>
              </div>
            </template>

            <el-form label-position="top" @submit.prevent>
              <div class="form-row">
                <el-form-item label="岗位名称">
                  <el-input v-model="jobForm.title" maxlength="120" placeholder="例如：高级后端开发工程师" />
                </el-form-item>
                <el-form-item label="公司">
                  <el-input v-model="jobForm.company" maxlength="120" placeholder="选填" />
                </el-form-item>
              </div>
              <el-form-item label="JD 正文">
                <el-input
                  v-model="jobForm.raw_text"
                  type="textarea"
                  :autosize="{ minRows: 8, maxRows: 12 }"
                  maxlength="6000"
                  show-word-limit
                  placeholder="粘贴岗位职责和任职要求，至少 20 个字符"
                />
              </el-form-item>
              <el-button type="primary" :icon="Upload" :loading="loading.job" @click="handleCreateJob">
                保存 JD
              </el-button>
            </el-form>
          </el-card>
        </section>

        <section id="match" class="content-grid dashboard-grid">
          <el-card class="panel-card" shadow="never">
            <template #header>
              <div class="panel-header">
                <div>
                  <h3>创建匹配任务</h3>
                  <p>选择一份简历和一个岗位，后台 Agent 会异步计算匹配度。</p>
                </div>
                <el-icon><Aim /></el-icon>
              </div>
            </template>

            <el-form label-position="top" @submit.prevent>
              <el-form-item label="选择简历">
                <el-select v-model="matchForm.resumeId" filterable placeholder="请选择简历">
                  <el-option
                    v-for="resume in resumes"
                    :key="resume.id"
                    :label="`${resume.title} · ${resume.years_of_experience || 0} 年`"
                    :value="resume.id"
                  />
                </el-select>
              </el-form-item>
              <el-form-item label="选择 JD">
                <el-select v-model="matchForm.jobId" filterable placeholder="请选择 JD">
                  <el-option
                    v-for="job in jobs"
                    :key="job.id"
                    :label="`${job.title}${job.company ? ` · ${job.company}` : ''}`"
                    :value="job.id"
                  />
                </el-select>
              </el-form-item>
              <el-button
                type="primary"
                :icon="Connection"
                :loading="loading.task"
                :disabled="!matchForm.resumeId || !matchForm.jobId"
                @click="handleCreateTask"
              >
                开始匹配
              </el-button>
            </el-form>

            <div class="latest-box" v-if="selectedTask">
              <div class="score-ring" :class="scoreClass(selectedTask.score)">
                {{ selectedTask.score ?? '--' }}
              </div>
              <div>
                <p>{{ taskTitle(selectedTask) }}</p>
                <el-tag :type="statusType(selectedTask.status)" size="small">
                  {{ statusLabel(selectedTask.status) }}
                </el-tag>
              </div>
            </div>
          </el-card>

          <el-card class="panel-card table-card" shadow="never">
            <template #header>
              <div class="panel-header compact">
                <div>
                  <h3>任务列表</h3>
                  <p>点击一行查看技能差距与优化建议。</p>
                </div>
              </div>
            </template>

            <el-table
              :data="tasks"
              height="360"
              empty-text="暂无匹配任务"
              highlight-current-row
              @row-click="selectTask"
            >
              <el-table-column label="任务" min-width="190">
                <template #default="{ row }">
                  <strong>#{{ row.id }}</strong>
                  <span class="muted-line">{{ taskTitle(row) }}</span>
                </template>
              </el-table-column>
              <el-table-column label="状态" width="92">
                <template #default="{ row }">
                  <el-tag :type="statusType(row.status)" size="small">
                    {{ statusLabel(row.status) }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="分数" width="92">
                <template #default="{ row }">
                  <el-tag :type="scoreLevel(row.score)" effect="plain">
                    {{ row.score ?? '--' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="更新时间" width="120">
                <template #default="{ row }">
                  {{ formatDateTime(row.updated_at) }}
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </section>

        <section class="content-grid detail-grid">
          <el-card class="panel-card" shadow="never">
            <template #header>
              <div class="panel-header compact">
                <div>
                  <h3>匹配结果</h3>
                  <p>展示 Agent 返回的命中技能、缺口与建议。</p>
                </div>
              </div>
            </template>

            <el-empty v-if="!selectedTask" description="选择或创建一个任务" />
            <div v-else-if="selectedTask.status === 'failed'" class="error-box">
              {{ selectedTask.error_message || '任务执行失败' }}
            </div>
            <div v-else class="result-panel">
              <div class="result-summary">
                <el-progress
                  type="dashboard"
                  :percentage="Math.round(selectedTask.score ?? 0)"
                  :status="progressStatus(selectedTask.score)"
                  :width="132"
                />
                <div>
                  <h4>{{ taskTitle(selectedTask) }}</h4>
                  <p>创建于 {{ formatDateTime(selectedTask.created_at) }}</p>
                  <p>更新于 {{ formatDateTime(selectedTask.updated_at) }}</p>
                </div>
              </div>

              <div class="tag-block">
                <span>命中技能</span>
                <div>
                  <el-tag
                    v-for="skill in selectedTask.result_json.matched_skills || []"
                    :key="skill"
                    type="success"
                    effect="light"
                  >
                    {{ skill }}
                  </el-tag>
                  <el-text v-if="!(selectedTask.result_json.matched_skills || []).length" type="info">
                    暂无命中技能
                  </el-text>
                </div>
              </div>

              <div class="tag-block">
                <span>待补齐技能</span>
                <div>
                  <el-tag
                    v-for="skill in selectedTask.result_json.missing_skills || []"
                    :key="skill"
                    type="danger"
                    effect="light"
                  >
                    {{ skill }}
                  </el-tag>
                  <el-text v-if="!(selectedTask.result_json.missing_skills || []).length" type="success">
                    当前技能要求已覆盖
                  </el-text>
                </div>
              </div>

              <el-divider />

              <ul class="suggestion-list">
                <li v-for="item in selectedTask.result_json.suggestions || []" :key="item">
                  {{ item }}
                </li>
              </ul>
            </div>
          </el-card>

          <el-card id="qa" class="panel-card qa-card" shadow="never">
            <template #header>
              <div class="panel-header">
                <div>
                  <h3>知识库问答</h3>
                  <p>基于已上传简历和 JD 的 RAG 检索结果回答。</p>
                </div>
                <el-icon><Search /></el-icon>
              </div>
            </template>

            <el-form label-position="top" @submit.prevent>
              <el-form-item label="问题">
                <el-input
                  v-model="qaForm.question"
                  type="textarea"
                  :autosize="{ minRows: 4, maxRows: 8 }"
                  placeholder="例如：这份简历和 Python 后端岗位的差距在哪里？"
                />
              </el-form-item>
              <div class="qa-actions">
                <el-input-number v-model="qaForm.top_k" :min="1" :max="20" controls-position="right" />
                <el-button
                  type="primary"
                  :icon="ChatLineRound"
                  :loading="loading.qa"
                  :disabled="qaForm.question.trim().length < 2"
                  @click="handleAsk"
                >
                  提问
                </el-button>
              </div>
            </el-form>

            <div v-if="qaAnswer" class="answer-box">
              <h4>回答</h4>
              <pre>{{ qaAnswer.answer }}</pre>
              <el-divider />
              <h4>引用来源</h4>
              <div class="citation-list">
                <el-tag
                  v-for="citation in qaAnswer.citations"
                  :key="`${citation.vector_id}-${citation.score}`"
                  effect="plain"
                >
                  {{ citation.source_type }} #{{ citation.source_id }} · {{ citation.vector_id }}
                </el-tag>
                <el-text v-if="!qaAnswer.citations.length" type="info">暂无引用</el-text>
              </div>
            </div>
          </el-card>
        </section>

        <section class="content-grid two-columns">
          <el-card class="panel-card list-card" shadow="never">
            <template #header>
              <div class="panel-header compact">
                <h3>简历库</h3>
              </div>
            </template>
            <div v-for="resume in resumes" :key="resume.id" class="entity-row">
              <div>
                <strong>{{ resume.title }}</strong>
                <small>{{ formatDateTime(resume.created_at) }}</small>
              </div>
              <div class="entity-tags">
                <el-tag size="small" effect="plain">{{ resume.years_of_experience || 0 }} 年</el-tag>
                <el-tag v-if="resume.skills" size="small" type="success" effect="plain">
                  {{ resume.skills }}
                </el-tag>
              </div>
            </div>
            <el-empty v-if="!resumes.length" description="暂无简历" />
          </el-card>

          <el-card class="panel-card list-card" shadow="never">
            <template #header>
              <div class="panel-header compact">
                <h3>JD 库</h3>
              </div>
            </template>
            <div v-for="job in jobs" :key="job.id" class="entity-row">
              <div>
                <strong>{{ job.title }}</strong>
                <small>{{ job.company || '未填写公司' }} · {{ formatDateTime(job.created_at) }}</small>
              </div>
              <div class="entity-tags">
                <el-tag size="small" effect="plain">{{ job.parsed_json.min_years || 0 }} 年</el-tag>
                <el-tag
                  v-for="skill in job.parsed_json.skills || []"
                  :key="skill"
                  size="small"
                  type="warning"
                  effect="plain"
                >
                  {{ skill }}
                </el-tag>
              </div>
            </div>
            <el-empty v-if="!jobs.length" description="暂无 JD" />
          </el-card>
        </section>
      </main>
    </div>
  </el-config-provider>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { zhCn } from 'element-plus/es/locales'
import { ElMessage } from 'element-plus'
import {
  Aim,
  Briefcase,
  ChatLineRound,
  Connection,
  DataAnalysis,
  Document,
  EditPen,
  Refresh,
  Search,
  Upload
} from '@element-plus/icons-vue'

import {
  askQuestion,
  createJob,
  createResume,
  createTask,
  getHealth,
  getTask,
  listJobs,
  listResumes,
  listTasks
} from './api/resumeOptimizer'
import type { AnalysisTask, JobDescription, QAResponse, Resume } from './types/domain'
import { formatDateTime, scoreLevel, statusLabel, statusType } from './utils/format'

const activeSection = ref('overview')
const healthStatus = ref('checking')
const resumes = ref<Resume[]>([])
const jobs = ref<JobDescription[]>([])
const tasks = ref<AnalysisTask[]>([])
const selectedTaskId = ref<number | null>(null)
const qaAnswer = ref<QAResponse | null>(null)
const pollingTimer = ref<number | undefined>()

const loading = reactive({
  refresh: false,
  resume: false,
  job: false,
  task: false,
  qa: false
})

const resumeForm = reactive({
  title: '',
  raw_text: ''
})

const jobForm = reactive({
  title: '',
  company: '',
  raw_text: ''
})

const matchForm = reactive<{
  resumeId?: number
  jobId?: number
}>({})

const qaForm = reactive({
  question: '',
  top_k: 5
})

const completedTasks = computed(() => tasks.value.filter((task) => task.status === 'completed').length)

const bestTask = computed(() => {
  return [...tasks.value]
    .filter((task) => task.score != null)
    .sort((a, b) => (b.score ?? 0) - (a.score ?? 0))[0]
})

const bestScoreText = computed(() => (bestTask.value?.score == null ? '--' : `${bestTask.value.score}`))

const selectedTask = computed(() => {
  if (selectedTaskId.value == null) {
    return tasks.value[0]
  }
  return tasks.value.find((task) => task.id === selectedTaskId.value) || tasks.value[0]
})

const healthText = computed(() => (healthStatus.value === 'ok' ? '服务在线' : '等待后端'))

async function refreshAll() {
  loading.refresh = true
  try {
    const [health, resumeList, jobList, taskList] = await Promise.all([
      getHealth().catch(() => ({ status: 'offline' })),
      listResumes(),
      listJobs(),
      listTasks()
    ])

    healthStatus.value = health.status
    resumes.value = resumeList
    jobs.value = jobList
    tasks.value = taskList

    if (!selectedTaskId.value && taskList.length) {
      selectedTaskId.value = taskList[0].id
    }
  } catch (error) {
    ElMessage.error(resolveError(error, '加载数据失败，请确认后端服务已启动'))
  } finally {
    loading.refresh = false
  }
}

async function handleCreateResume() {
  if (!resumeForm.title.trim() || resumeForm.raw_text.trim().length < 20) {
    ElMessage.warning('请填写标题，并输入至少 20 个字符的简历正文')
    return
  }

  loading.resume = true
  try {
    const resume = await createResume({
      title: resumeForm.title.trim(),
      raw_text: resumeForm.raw_text.trim()
    })
    resumes.value = [resume, ...resumes.value]
    resumeForm.title = ''
    resumeForm.raw_text = ''
    ElMessage.success('简历已保存并写入知识库')
  } catch (error) {
    ElMessage.error(resolveError(error, '保存简历失败'))
  } finally {
    loading.resume = false
  }
}

async function handleCreateJob() {
  if (!jobForm.title.trim() || jobForm.raw_text.trim().length < 20) {
    ElMessage.warning('请填写岗位名称，并输入至少 20 个字符的 JD 正文')
    return
  }

  loading.job = true
  try {
    const job = await createJob({
      title: jobForm.title.trim(),
      company: jobForm.company.trim(),
      raw_text: jobForm.raw_text.trim()
    })
    jobs.value = [job, ...jobs.value]
    jobForm.title = ''
    jobForm.company = ''
    jobForm.raw_text = ''
    ElMessage.success('JD 已保存并写入知识库')
  } catch (error) {
    ElMessage.error(resolveError(error, '保存 JD 失败'))
  } finally {
    loading.job = false
  }
}

async function handleCreateTask() {
  if (!matchForm.resumeId || !matchForm.jobId) {
    ElMessage.warning('请选择简历和 JD')
    return
  }

  loading.task = true
  try {
    const task = await createTask(matchForm.resumeId, matchForm.jobId)
    tasks.value = [task, ...tasks.value]
    selectedTaskId.value = task.id
    ElMessage.success('匹配任务已创建')
    pollTask(task.id)
  } catch (error) {
    ElMessage.error(resolveError(error, '创建匹配任务失败'))
  } finally {
    loading.task = false
  }
}

async function handleAsk() {
  if (qaForm.question.trim().length < 2) {
    ElMessage.warning('请输入至少 2 个字符的问题')
    return
  }

  loading.qa = true
  try {
    qaAnswer.value = await askQuestion({
      question: qaForm.question.trim(),
      top_k: qaForm.top_k
    })
  } catch (error) {
    ElMessage.error(resolveError(error, '问答请求失败'))
  } finally {
    loading.qa = false
  }
}

function selectTask(task: AnalysisTask) {
  selectedTaskId.value = task.id
  if (task.status === 'created' || task.status === 'processing') {
    pollTask(task.id)
  }
}

function taskTitle(task: AnalysisTask) {
  const resume = resumes.value.find((item) => item.id === task.resume_id)
  const job = jobs.value.find((item) => item.id === task.job_id)
  return `${resume?.title || `简历 #${task.resume_id}`} / ${job?.title || `JD #${task.job_id}`}`
}

function scoreClass(score: number | null) {
  if (score == null) {
    return 'muted'
  }
  if (score >= 85) {
    return 'strong'
  }
  if (score >= 65) {
    return 'medium'
  }
  return 'low'
}

function progressStatus(score: number | null | undefined) {
  if (score == null) {
    return undefined
  }
  if (score >= 85) {
    return 'success'
  }
  if (score < 60) {
    return 'exception'
  }
  return undefined
}

async function pollTask(taskId: number) {
  window.clearInterval(pollingTimer.value)
  pollingTimer.value = window.setInterval(async () => {
    const task = await getTask(taskId).catch(() => null)
    if (!task) {
      return
    }

    const index = tasks.value.findIndex((item) => item.id === task.id)
    if (index >= 0) {
      tasks.value.splice(index, 1, task)
    } else {
      tasks.value = [task, ...tasks.value]
    }

    if (task.status === 'completed' || task.status === 'failed') {
      window.clearInterval(pollingTimer.value)
    }
  }, 1800)
}

function scrollTo(section: string) {
  activeSection.value = section
  document.getElementById(section)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function resolveError(error: unknown, fallback: string) {
  if (typeof error === 'object' && error && 'response' in error) {
    const response = (error as { response?: { data?: { detail?: string } } }).response
    return response?.data?.detail || fallback
  }
  return fallback
}

onMounted(() => {
  refreshAll()
})

onBeforeUnmount(() => {
  window.clearInterval(pollingTimer.value)
})
</script>
