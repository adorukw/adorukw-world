# AdoruWorld 前端

在仓库根目录用 `make dev` 联调，`make dev-web` 单独启动前端。开发服务器默认将站点下的 API 和媒体请求转发到本机 8001 端口。个人设置写在 `.env.local`，可用变量见 [.env.example](.env.example)。

- `npm test` 检查请求、错误处理和表单转换。
- 在仓库根目录用 `make build` 执行 Vue 类型检查并生成 `dist/`。
- `npm run notes:index` 更新笔记目录快照，详见[笔记目录说明](../docs/5_笔记目录与限流处理.md)。

运行地址和 SSH 端口转发见[启动指南](../docs/3_前端启动.md)。各模块职责、接口约定和部署流程见[系统架构与部署](../docs/8_系统架构与部署.md)。
