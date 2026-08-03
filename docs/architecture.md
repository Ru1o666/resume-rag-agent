# RAG 多智能体简历优化系统架构

本项目按图片中的项目描述复刻了一个相近的后端服务，核心技术栈是 Python、FastAPI、SQLModel、SQLAlchemy、MySQL、ChromaDB、LangChain 思路、ReAct/Multi-Agent 思路、HyDE、MQE、BM25、JWT、Pytest。

## 后端数据如何对接

后端入口是 `app/main.py`，FastAPI 将 RESTful API 分为四类：

- `/api/resumes`：上传、保存简历，并触发简历内容入库和知识库索引。
- `/api/jobs`：上传、保存 JD，并触发 JD 解析和知识库索引。
- `/api/tasks`：创建简历和 JD 的匹配分析任务，任务状态从 `created` 到 `processing`，最后进入 `completed` 或 `failed`。
- `/api/qa`：对私有知识库提问，返回答案和引用来源。

数据模型在 `app/db/models.py`：

- `User`：用户账号，可扩展 JWT 登录。
- `Resume`：简历原文、技能、经验年限。
- `JobDescription`：JD 原文和结构化解析结果。
- `AnalysisTask`：分析任务、任务状态、匹配分和优化建议。
- `KnowledgeChunk`：RAG 分块元数据，MySQL 保存 chunk 文本和来源，ChromaDB 保存向量索引。
- `QARecord`：历史问答记录，便于后续追踪和评估。

数据库连接在 `app/db/session.py`。默认本地使用 SQLite，生产或面试项目演示时把 `.env.example` 复制为 `.env`，配置：

```env
DATABASE_URL=mysql+pymysql://resume_user:resume_password@127.0.0.1:3306/resume_rag
```

启动时 `SQLModel.metadata.create_all(engine)` 会根据模型建表。真实生产建议改成 Alembic 做版本化迁移。

## RAG 是如何构建的

RAG 管线在 `app/services/rag/pipeline.py`，流程如下：

1. 数据进入系统：用户上传简历或 JD。
2. 文本清洗和分块：`chunk_text` 按固定长度和 overlap 切块，避免检索时上下文过长。
3. 元数据落 MySQL：每个 chunk 保存到 `KnowledgeChunk`，记录 `source_type`、`source_id`、`chunk_index`、`vector_id`。
4. 向量入 ChromaDB：同一批 chunk 通过 `ChromaVectorStore.upsert` 写入 ChromaDB，`vector_id` 与 MySQL 中的 chunk 对齐。
5. 查询扩展：`HybridRetriever._expand_query` 同时保留原问题、HyDE 假设答案、多路关键词查询，相当于 MQE。
6. 多路召回：BM25 做关键词召回，向量相似度做语义召回。
7. 融合排序：使用 Reciprocal Rank Fusion 合并 BM25 和向量召回结果。
8. 生成回答：`SearchQAAgent` 接收 top-k 证据，输出答案和 citations。真实项目中这里替换为 LLM 调用，并通过 JSON Schema 约束输出。

当前 embedding 使用 `HashEmbeddingFunction`，它是本地可运行的确定性向量实现，方便不联网也能跑通测试。实际项目应替换为 OpenAI、通义千问、智谱或本地 bge/m3e embedding。

## Agent 如何协作

`app/services/agents.py` 中模拟了三类 Agent：

- `JDParserAgent`：抽取岗位技能、年限、职责、要求。
- `ResumeAnalyzerAgent`：抽取简历技能、项目经历、经验年限。
- `MatchAgent`：比较 JD 和简历，生成匹配分、命中技能、缺失技能和优化建议。
- `SearchQAAgent`：检索问答 Agent，基于 RAG 证据生成回答。

任务编排在 `app/services/workflow.py`。创建任务后，FastAPI `BackgroundTasks` 异步调用 `run_analysis_task`，并把失败异常写入 `AnalysisTask.error_message`，避免模型或解析失败影响主流程。

## 在 PyCharm 中运行

1. 在 PyCharm 打开项目目录 `D:\简历优化多agent`。
2. 使用 Python 3.11 或 3.12 创建虚拟环境。你当前 `.venv` 显示是 Python 3.14，很多 AI 依赖可能暂时不稳定，建议换成 3.11/3.12。
3. 安装依赖：

```powershell
pip install -r requirements.txt
```

4. 复制环境变量：

```powershell
Copy-Item .env.example .env
```

5. 如需 MySQL，创建数据库并修改 `.env` 中的 `DATABASE_URL`。不配置时会使用 SQLite 本地文件。
6. 启动：

```powershell
python main.py
```

启动后访问：

- Swagger 文档：`http://127.0.0.1:8000/docs`
- 健康检查：`http://127.0.0.1:8000/api/health`

## 面试描述建议

可以这样讲项目：

我基于 FastAPI 和 SQLModel 设计了简历、JD、分析任务、知识分块、历史问答等 RESTful API 和数据模型，MySQL 保存业务数据与 RAG 元数据，ChromaDB 保存向量索引。RAG 链路中先对简历/JD 分块，然后进行 HyDE 假设答案扩写和 MQE 多路查询扩展，再结合 BM25 关键词召回与向量召回，最后用 RRF 融合排序，记录 Recall@5、TopK 命中率等指标评估检索质量。Agent 层拆分为 JD 解析、简历分析、检索问答和匹配建议生成，通过统一任务上下文传递结构化 JSON，异步任务状态支持创建、处理中、完成和失败，提升了模型调用失败时主流程的稳定性。
