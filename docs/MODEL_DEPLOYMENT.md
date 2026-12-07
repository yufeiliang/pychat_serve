# 向量模型部署

在项目根目录使用项目虚拟环境执行一次：

```powershell
.\.venv\Scripts\python.exe -m scripts.download_embedding
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

下载命令是唯一主动联网准备模型的入口。默认下载到 `model-dir/bge-m3`。
现有 Hugging Face 缓存不会被删除；首次准备独立目录仍可能传输或复制文件，
请勿同时运行旧的模型下载。也可将完整模型目录复制到目标位置。

服务始终使用本地文件，在启动阶段加载模型、预热并打开向量库。
目录不存在、文件不完整或加载失败会阻止启动，并在终端给出具体原因，
不会等待用户提问后自动下载。重启仍需加载进内存；每个 worker 会单独加载一份模型。

配置支持环境变量或项目根目录的 `.env`：

```dotenv
EMBEDDING_MODEL=BAAI/bge-m3
EMBEDDING_REVISION=main
EMBEDDING_MODEL_PATH=model-dir/bge-m3
```

`EMBEDDING_MODEL` 和 `EMBEDDING_REVISION` 用于下载命令；运行时以
`EMBEDDING_MODEL_PATH` 的实际文件为准。相对模型路径始终相对项目根目录，
绝对路径可指向外部磁盘。移动模型时复制整个目录并更新此配置即可。
下载命令会解析具体 commit，写入目录中的 `deployment-model.json`。
正式部署时将输出的 commit 设置为 `EMBEDDING_REVISION`，确保重复部署使用同一版本。

模型准备完成后，可执行 `docker compose up --build`。
Compose 将宿主机 `model-dir` 只读挂载到 `/models`，模型不进入镜像，
重建容器不会删除模型；`data` 挂载保存默认 Chroma 数据。
现有数据库、Redis、Ollama 地址仍需按部署环境设置；容器中的 `127.0.0.1`
指容器自身，Windows Docker Desktop 上的宿主机服务可使用 `host.docker.internal`。

更换模型或影响向量输出的版本时，应使用新的向量库目录并重新导入原始文档，
不要混用旧模型生成的向量。单纯移动同一份模型文件不需要重新生成向量。
