# LangChain RAG 系统

基于 FastAPI、Ollama 和 Chroma 的知识库问答服务，支持用户认证、文档上传、流式回答，以及 Agent 按需调用知识库和联网搜索。

## 项目结构

```text
app/
  agent/       Agent 执行流程和检索工具
  api/         FastAPI 路由
  config/      环境配置
  core/        认证、数据库、Redis、日志等基础设施
  crud/        数据访问
  exception/   异常处理
  llm/         模型客户端
  models/      数据库模型
  rag/         文档处理、向量模型及向量库
  schema/      请求和响应结构
  service/     业务服务
  main.py      应用入口
docs/          认证及模型部署说明
scripts/       模型下载和密码迁移等运维脚本
tests/         自动化测试
```

`model-dir/`、`data/`、`chroma_db/`、`uploads/`、`logs/` 为本地模型或运行数据，不加入 Git。虚拟环境、IDE 配置和 `.env` 同样忽略。取消跟踪不会删除本地文件，也不会清除 Git 历史中的旧版本。

## 本地启动

在项目根目录执行（Windows PowerShell）：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

编辑根目录 `.env`，设置 MySQL、Redis、Ollama 地址和随机 JWT 密钥。配置读取根目录 `.env`，`app/.env` 不作为根目录启动时的配置文件。准备好 MySQL 数据库和 Ollama 模型后执行：

```powershell
.\.venv\Scripts\python.exe -m app.init_db
.\.venv\Scripts\python.exe -m scripts.download_embedding
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

接口文档：<http://localhost:8000/docs>。启动前确保 8000 端口未被另一个后端进程占用。

## 测试

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

测试使用替身模型、模拟搜索和内存数据库，不要求真实模型推理或联网搜索。

## 相关说明

- [注册、登录与旧密码迁移](docs/AUTH.md)
- [本地向量模型与容器部署](docs/MODEL_DEPLOYMENT.md)
- 联网搜索通过 `ddgs` 返回网页标题、链接和摘要；搜索依赖外网可达性，失败会作为工具错误交给 Agent。
