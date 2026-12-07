# 注册与登录

重启 API 服务后，在 `/docs` 测试。默认接口前缀为 `/api`。

## 注册

`POST /api/user/create`，JSON 请求体：

```json
{"username": "alice", "password": "test-pass-123"}
```

用户名去除首尾空格后不能为空，最长 50 字符；新密码为 8–1024 字符。
密码使用带随机盐的 PBKDF2-SHA256 哈希存储，适配现有 `password VARCHAR(100)`，
无需修改表结构。重复用户名返回 HTTP 409，参数校验失败返回 422。
此接口作为公开注册入口，不授予管理员权限。

## 登录与鉴权

`POST /api/auth/login` 改为接收 JSON，不再接受 URL 查询参数：

```json
{"username": "alice", "password": "test-pass-123"}
```

成功响应的 `data` 包含 `access_token`、`token_type`、`expires_in`（秒）和
`user`（仅 id、username）。用户名不存在和密码错误均返回相同的 HTTP 401。
不再存在写死的 `admin/123456` 登录入口。

后续请求使用请求头：

```http
Authorization: Bearer <access_token>
```

在 Swagger `/docs` 点击 Authorize，输入 token。
`GET /api/auth/me` 返回当前用户；聊天接口继续使用同一鉴权依赖。
token 必须带有效期和用户 ID，且用户必须仍存在于数据库。
旧版本以用户名为 subject 的 token 失效，需要重新登录。

当前为 access token 登录，过期后重新登录；未实现 refresh token 或服务端退出撤销。
部署前通过 `JWT_SECRET_KEY` 环境变量设置随机密钥，替换开发默认值，
可用 `python -c "import secrets; print(secrets.token_urlsafe(48))"` 生成。
所有服务实例使用相同密钥；更换密钥会使旧 token 失效。

## 旧明文密码迁移

登录接口不会回退到明文密码比较。先备份数据库并暂停注册等用户写入操作，
在项目根目录使用相同数据库配置执行：

```powershell
# 仅显示待迁移数量，不修改数据库
.\.venv\Scripts\python.exe -m scripts.migrate_user_passwords
# 将旧明文密码转换为哈希，密码本身不变
.\.venv\Scripts\python.exe -m scripts.migrate_user_passwords --apply
```

迁移会跳过已采用当前哈希格式的记录，可重复执行。
遇到以 `$` 开头、无法识别的值会中止并回滚，以免将未知哈希二次哈希；
这类记录需要先确认原始格式并单独迁移或重置密码。
此次代码修改未连接真实数据库执行迁移。

## 验证

```powershell
.\.venv\Scripts\python.exe -B -m unittest tests.test_auth -v
```

测试使用独立内存 SQLite，覆盖注册、哈希存储、重复用户名、登录、无效/过期
token、已删除用户及旧密码迁移，不访问实际 MySQL 或模型服务。
