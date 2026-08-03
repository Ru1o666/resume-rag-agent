# RAG 多智能体简历优化系统

这是一个按截图项目描述复刻的相近后端项目，适合在 PyCharm 中继续开发和演示。项目目标是解决求职场景中“简历内容分散、岗位理解成本高、回答缺少依据”的问题，提供简历上传、JD 解析、简历-JD 匹配评分、优化建议生成和私有知识库问答能力。

## 技术栈

- Python
- FastAPI
- SQLModel / SQLAlchemy
- MySQL，默认也支持 SQLite 便于本地启动
- ChromaDB
- LangChain 风格 RAG 管线
- ReAct / Multi-Agent 思路
- HyDE
- MQE
- BM25
- JWT 预留
- Pytest

## 项目结构

```text
.
├── app
│   ├── api/routes          # RESTful API
│   ├── core                # 配置、安全工具
│   ├── db                  # SQLModel 数据模型和数据库会话
│   └── services
│       ├── rag             # 分块、向量库、混合检索、RAG 管线
│       ├── agents.py       # JD 解析、简历分析、匹配、问答 Agent
│       └── workflow.py     # 异步任务状态流转
├── docs/architecture.md    # 详细架构说明
├── tests                   # 单元测试
├── main.py                 # PyCharm 可直接运行入口
├── requirements.txt
└── .env.example
```

## PyCharm 运行方式

建议使用 Python 3.11 或 3.12。当前机器里的 `.venv` 是 Python 3.14，而且标准库损坏，`pip` 无法正常执行，所以建议在 PyCharm 里重新创建解释器。

1. 打开 PyCharm，选择本项目目录：`D:\简历优化多agent`。
2. 设置解释器：`Settings -> Project -> Python Interpreter`，选择 Python 3.11/3.12。
3. 在 PyCharm Terminal 中安装依赖：

```powershell
pip install -r requirements.txt
```

4. 复制环境变量：

```powershell
Copy-Item .env.example .env
```

5. 不配置 MySQL 时，默认使用本地 SQLite：

```env
DATABASE_URL=sqlite:///./resume_rag.db
```

6. 如果要对接 MySQL，先创建数据库：

```sql
CREATE DATABASE resume_rag CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'resume_user'@'%' IDENTIFIED BY 'resume_password';
GRANT ALL PRIVILEGES ON resume_rag.* TO 'resume_user'@'%';
FLUSH PRIVILEGES;
```

然后在 `.env` 中配置：

```env
DATABASE_URL=mysql+pymysql://resume_user:resume_password@127.0.0.1:3306/resume_rag
```

7. 启动后端：

```powershell
python main.py
```

访问：

- API 文档：`http://127.0.0.1:8000/docs`
- 健康检查：`http://127.0.0.1:8000/api/health`

## 后端数据如何对接

后端使用 FastAPI 暴露 RESTful API，使用 SQLModel 定义业务表，底层通过 SQLAlchemy engine 连接 MySQL。核心连接代码在 `app/db/session.py`：

```python
engine = create_engine(settings.database_url, echo=settings.app_env == "local")
```

系统启动时执行：

```python
SQLModel.metadata.create_all(engine)
```

这会根据 `app/db/models.py` 中的模型自动建表。面试或生产项目中可以进一步接 Alembic，做数据库迁移版本管理。

核心业务表如下：

- `User`：用户账号信息，后续可对接 JWT 登录。
- `Resume`：保存简历标题、原文、技能、经验年限。
- `JobDescription`：保存 JD 标题、公司、原文、结构化解析结果。
- `AnalysisTask`：保存简历-JD 分析任务，记录状态、评分、结果 JSON、错误信息。
- `KnowledgeChunk`：保存 RAG 分块文本和元数据，用 `vector_id` 关联 ChromaDB。
- `QARecord`：保存历史问答记录和引用来源。

数据进入系统后的链路是：

```text
上传简历/JD
  -> FastAPI 接收请求
  -> Agent 提取结构化信息
  -> SQLModel 写入 MySQL
  -> 文本分块写入 KnowledgeChunk
  -> 向量写入 ChromaDB
  -> 问答或匹配任务读取 MySQL + ChromaDB
```

## RAG 是如何构建的

RAG 的主入口是 `app/services/rag/pipeline.py`。

### 1. 文本分块

简历和 JD 上传后，会调用 `chunk_text` 做固定长度切分，并保留 overlap：

```text
原始文本 -> 清洗空白字符 -> 600 字符切块 -> 80 字符重叠
```

重叠的目的是减少段落边界导致的信息丢失，比如“项目背景”和“技术结果”刚好被切到两个 chunk 时，检索仍能拿到上下文。

### 2. MySQL 保存分块元数据

每个 chunk 会写入 `KnowledgeChunk`：

```text
source_type: resume/job
source_id: 简历 ID 或 JD ID
chunk_index: 第几个分块
content: 分块文本
vector_id: resume:1:0 这种可追踪 ID
meta_json: 来源元数据
```

这样做的好处是，向量库只负责相似度检索，业务系统仍然可以在 MySQL 中追踪来源、用户、历史记录和任务结果。

### 3. ChromaDB 保存向量

同一批 chunk 会通过 `ChromaVectorStore.upsert` 写入 ChromaDB。ChromaDB 里保存：

```text
ids: vector_id
documents: chunk 文本
metadatas: source_type/source_id/chunk_index
embeddings: 文本向量
```

当前项目为了本地无 API Key 也能跑通，使用 `HashEmbeddingFunction` 做确定性本地 embedding。真实项目中建议替换为：

- OpenAI `text-embedding-3-small`
- 通义千问 embedding
- 智谱 embedding
- bge-m3 / m3e 等本地向量模型

### 4. HyDE 和 MQE 查询扩展

用户提问时，不只拿原问题检索，而是构造多路查询：

- 原始问题：保留用户真实意图。
- HyDE 假设答案：先构造一段“可能答案”，用答案视角召回相关文档。
- 关键词改写：把问题转成更适合 BM25 的关键词形式。

代码在 `HybridRetriever._expand_query`：

```python
hyde = f"候选简历或岗位知识中可能包含以下回答依据：{query}"
keyword = " ".join(query.replace("，", " ").replace("？", " ").split())
return [query, hyde, keyword]
```

真实项目中，HyDE 可以调用 LLM 生成更完整的假设答案，MQE 可以生成 3 到 5 个不同角度的问题改写。

### 5. BM25 + 向量混合召回

RAG 召回使用两条路线：

- BM25：适合精确关键词，比如 `FastAPI`、`MySQL`、`JWT`。
- 向量召回：适合语义相似，比如“后端持久化”能召回“SQLModel 数据建模和 MySQL 入库”。

代码在 `HybridRetriever.retrieve`：

```text
expanded_queries
  -> BM25Okapi 关键词召回
  -> embedding cosine 语义召回
  -> RRF 融合排序
  -> 返回 top_k chunks
```

### 6. RRF 融合排序

BM25 和向量召回的分数尺度不同，不能简单相加。项目使用 Reciprocal Rank Fusion，根据排名融合：

```text
score = 1 / (k + rank)
```

同一个 chunk 如果在 BM25 和向量召回中都排得靠前，融合后得分更高。

### 7. 生成答案并记录引用

`/api/qa` 会返回：

```json
{
  "answer": "...",
  "citations": [
    {
      "source_type": "resume",
      "source_id": 1,
      "vector_id": "resume:1:0",
      "score": 0.03252
    }
  ]
}
```

真实接 LLM 时，应把检索到的 contexts 放入 Prompt，并约束模型输出 JSON Schema，例如：

```json
{
  "answer": "string",
  "evidence": ["string"],
  "suggestions": ["string"],
  "confidence": 0.0
}
```

## 接口调用顺序

1. 上传简历：

```http
POST /api/resumes
{
  "title": "后端开发简历",
  "raw_text": "3年 Python FastAPI MySQL 项目经验，负责 RAG 简历优化系统..."
}
```

2. 上传 JD：

```http
POST /api/jobs
{
  "title": "Python 后端工程师",
  "company": "Example",
  "raw_text": "要求熟悉 Python、FastAPI、MySQL，有 RAG 或 LLM 应用经验..."
}
```

3. 创建匹配任务：

```http
POST /api/tasks
{
  "resume_id": 1,
  "job_id": 1
}
```

4. 查询任务结果：

```http
GET /api/tasks/1
```

5. 知识库问答：

```http
POST /api/qa
{
  "question": "这份简历和 Python 后端岗位的差距在哪里？",
  "top_k": 5
}
```

## 后续可扩展方向

- 用 Alembic 管理 MySQL 表结构迁移。
- 接入真实 LLM，让 JD 解析、简历分析和优化建议按 JSON Schema 输出。
- 引入 Celery/Redis 替代 FastAPI BackgroundTasks，支持更可靠的异步任务队列。
- 增加 JWT 登录和用户级知识库隔离。
- 增加 RAG 评估集，计算 Recall@5、MRR、首条命中率、答案引用准确率。
- 增加 Docker Compose，一键启动 MySQL、ChromaDB 和 FastAPI。
