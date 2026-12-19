# 通过 SSH 跳板访问博客

Aurorax 经 Wujie 登录 Server。浏览器只用本机的 18080，Server 由系统 Nginx 在 80 端口按路径分发。前端发布和后端启动见[手动部署教程](8_系统架构与部署.md#6-用-nginx-运行个人博客)。

## 在 Aurorax 配置一次

在 `~/.ssh/config` 的现有 `Host server` 段保留 `HostName`、`User` 和 `ProxyJump wujie`。把博客、音准练习和编辑器的旧转发换成这一行。

```sshconfig
    LocalForward 127.0.0.1:18080 127.0.0.1:80
```

关闭占用本地 18080 的旧连接。以后运行 `ssh server` 并保持连接，即可从 Aurorax 打开下面的地址。不需要另外转发 8000 或 8080。

| 应用 | Aurorax 浏览器地址 | Server 上的来源 |
| --- | --- | --- |
| 博客 | [首页](http://127.0.0.1:18080/adoru-world/) · [系统信息](http://127.0.0.1:18080/adoru-world/api/v2/system/info) | `/var/www/adoru-world/` 和 FastAPI 8000 |
| 音准练习 | [Intone](http://127.0.0.1:18080/pratise-intonation/) | `/var/www/pratise-intonation/` |
| 在线编辑器 | [code-server](http://127.0.0.1:18080/code-server/) | code-server 8080 |

若想用同一地址查看 `npm run dev` 的实时效果，可按[通过 18080 开发和浏览博客](3_前端启动.md#通过-18080-开发和浏览博客)调整一次 Nginx。

## Server 端配置

博客、音准练习和编辑器共用系统 Nginx。首次设置见[完整 webapps 示例](8_系统架构与部署.md#首次配置网站目录和-webapps)。以后更新网页只需[重新构建前端](8_系统架构与部署.md#日常更新)，不用改 SSH 配置。

同一入口下的路径属于[同一浏览器源](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Same-origin_policy)，请只放置相互信任的应用。Nginx 的访问规则不影响 code-server 自身的 8080 端口。若只用代理访问，可将 `~/.config/code-server/config.yaml` 的 `bind-addr` 设为 `127.0.0.1:8080`，保留认证，保存工作后重启 code-server。

## 排查访问问题

- **只有音准练习能打开**。在 Server 检查 `/var/www/adoru-world/index.html` 是否存在、`/etc/nginx/sites-enabled/webapps` 是否指向编辑的文件，以及配置修改后是否已通过检查并重载。
- **博客能打开，接口返回 502**。在 Server 访问 `curl http://127.0.0.1:8000/api/v2/system/info`，确认后端已启动。编辑器返回 502 时检查 8080。
- **Server 正常，Aurorax 无法访问**。在 Aurorax 运行 `ssh -G server` 查看生效的 `localforward`，确认右侧目标是 `127.0.0.1:80`。如果提示本地端口已占用，只保留一个转发连接，或同时修改左侧端口与浏览器端口。
