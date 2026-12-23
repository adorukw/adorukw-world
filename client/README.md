# AdoruWorld 前端

在仓库根目录用 `make dev` 联调，`make dev-web` 单独启动前端。开发服务器默认将站点下的 API 和媒体请求转发到本机 8001 端口。个人设置写在 `.env.local`，可用变量见 [.env.example](.env.example)。

## 源码结构

- `src/app/`：`main.ts` 创建应用并安装 Pinia、Router，`App.vue` 提供全局音乐与路由出口，`router.ts` 声明页面路由、标题和权限守卫。
- `src/modules/`：按业务垂直切片，包含 `shell`、`site`、`posts`、`catalog`、`dex`、`media`、`notes`、`search`、`auth`、`library`、`backup`、`admin`。模块私有的接口、类型、状态、组件、视图和工具放在各自目录。
- `src/shared/`：HTTP 请求与分页资源、运行时和城镇配置、导航常量、通用类型、组合函数、工具和通用 UI 组件。
- `src/styles/`：`index.css` 引入 Tailwind 与全局主题样式。
- `src/assets/`：背景音乐、字体和界面素材。

依赖方向为 `app → modules → shared`，`shared` 不反向引用业务模块；模块之间可显式引用，但不要形成循环。

## 开发检查

- `npm test` 检查请求、错误处理和表单转换。
- 在仓库根目录用 `make build` 执行 Vue 类型检查并生成 `dist/`。
- `npm run notes:index` 更新 `src/modules/notes/notes-index.json`，详见[笔记目录说明](../docs/5_笔记目录与限流处理.md)。

运行地址和 SSH 端口转发见[启动指南](../docs/3_前端启动.md)。各模块职责、接口约定和部署流程见[系统架构与部署](../docs/8_系统架构与部署.md)。
