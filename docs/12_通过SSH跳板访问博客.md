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

## 手机通过 Tailscale 直连

手机和 Server 接入同一个 Tailscale 网络后，手机直接访问 Server 的 80 端口。Aurorax 仍通过 SSH 转发访问，不需要一直开机。下面的地址只作示例，请换成自己的设备地址。

1. 在 Server 上运行 `tailscale ip -4` 查看服务器地址，再用 `tailscale status` 确认手机在线并查看手机地址。若配置过 Tailscale 访问策略，需允许手机访问 Server 的 TCP 80。
2. 执行 `sudo nano /etc/nginx/sites-available/webapps`。在已有的 `server` 块里，把**手机的 Tailscale IPv4** 加在 `deny all;` 之前。保留本机规则和音准练习现有的静态页访问范围。

```nginx
allow 127.0.0.1;
allow 100.101.102.103;  # 示例，替换为手机的 Tailscale IPv4
deny all;
```

3. 如果博客启用了 Vite 代理，按[前端启动指南](3_前端启动.md#通过-18080-开发和浏览博客)在 `location /adoru-world/` 内将非本机请求转到 `@adoru_static`。保留该命名位置继承的访问限制。博客 API 和上传文件继续走各自的代理路径。只使用静态部署时无需这一步。
4. 执行 `sudo /usr/sbin/nginx -t && sudo systemctl reload nginx`。在手机浏览器里用**服务器的 Tailscale IPv4** 打开下面的地址，明确使用 `http://`。

| 应用 | 示例地址 |
| --- | --- |
| 博客 | `http://100.110.120.130/adoru-world/` |
| 音准练习 | `http://100.110.120.130/pratise-intonation/` |
| 在线编辑器 | `http://100.110.120.130/code-server/` |

手机访问的是服务器上已发布的前端。SSH 转发的 `127.0.0.1:18080` 只在 Aurorax 上有效。换手机或设备地址变化时，及时移除旧地址并更新放行规则。

## Server 端配置

博客、音准练习和编辑器共用系统 Nginx。首次设置见[完整 webapps 示例](8_系统架构与部署.md#首次配置网站目录和-webapps)。以后更新网页只需[重新构建前端](8_系统架构与部署.md#日常更新)，不用改 SSH 配置。

同一入口下的路径属于[同一浏览器源](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Same-origin_policy)，请只放置相互信任的应用。Nginx 的访问规则不影响 code-server 自身的 8080 端口。若只用代理访问，可将 `~/.config/code-server/config.yaml` 的 `bind-addr` 设为 `127.0.0.1:8080`，保留认证，保存工作后重启 code-server。

## 排查访问问题

- **手机收到 403**。检查 `webapps` 放行的是否为手机地址、规则是否排在 `deny all;` 前、重载是否成功。Nginx [按顺序匹配来源地址](https://nginx.org/en/docs/http/ngx_http_access_module.html)，某个位置自定义了访问规则时，不再继承上层规则。
- **手机连音准练习也超时**。先检查手机是否已连接 Tailscale、服务器地址是否正确，再核对访问策略和防火墙。设备间能 ping 通也需要单独验证 HTTP。
- **只有音准练习能打开**。在 Server 检查 `/var/www/adoru-world/index.html` 是否存在、`/etc/nginx/sites-enabled/webapps` 是否指向编辑的文件，以及配置修改后是否已通过检查并重载。
- **博客能打开，接口返回 502**。在 Server 访问 `curl http://127.0.0.1:8000/api/v2/system/info`，确认后端已启动。编辑器返回 502 时检查 8080。
- **Server 正常，Aurorax 无法访问**。在 Aurorax 运行 `ssh -G server` 查看生效的 `localforward`，确认右侧目标是 `127.0.0.1:80`。如果提示本地端口已占用，只保留一个转发连接，或同时修改左侧端口与浏览器端口。
