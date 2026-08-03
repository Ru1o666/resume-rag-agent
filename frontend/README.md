# 简历优化多 Agent 前端

基于 Vue 3、Vite、TypeScript 和 Element Plus 构建的前端工作台。

## 功能

- 后端健康状态检查
- 简历创建与列表展示
- JD 创建与结构化结果展示
- 简历/JD 匹配任务创建、列表展示和结果查看
- 匹配任务状态轮询
- RAG 知识库问答与引用来源展示

## 本地启动

先启动后端：

```powershell
python main.py
```

后端默认监听：

```text
http://127.0.0.1:8010
```

再启动前端：

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

前端默认监听：

```text
http://127.0.0.1:5173
```

Vite 已配置 `/api` 代理到 `http://127.0.0.1:8010`，因此前端代码中统一使用 `/api` 作为请求前缀。

## 构建

```powershell
npm.cmd run build
```

构建产物输出到 `frontend/dist`。
