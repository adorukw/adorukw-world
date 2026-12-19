# 通过 SSH 跳板访问博客

Aurorax 已配置 `Host server` 和 `ProxyJump wujie`，能用 `ssh server` 登录虚拟机即可沿用现有配置。跳板机和虚拟机的 IP 只需在 Aurorax 的 SSH 配置中维护。

## 使用系统 Nginx 统一入口

### 1. 在 Server 上安装 webapps

[deploy/webapps](../deploy/webapps) 是这台虚拟机的完整站点配置。现有的 `/etc/nginx/sites-enabled/webapps` 已指向 `/etc/nginx/sites-available/webapps`，无需再建链接。整个文件包含 `map` 和 `server`，不能嵌套到原来的 `server` 里。安装前如已添加其他应用，请先合并对应的 `location`。

确认 FastAPI 正在 `127.0.0.1:8000` 运行，code-server 使用 8080。接着在 Server 的项目根目录执行以下命令。先构建并发布博客，再备份原配置并安装新文件。只有检查通过才会重载。

```bash
make build &&
sudo install -d -m 755 /var/www/adoru-world &&
sudo cp -R client/dist/. /var/www/adoru-world/ &&
sudo cp -a /etc/nginx/sites-available/webapps "/etc/nginx/sites-available/webapps.bak.$(date +%Y%m%d-%H%M%S)" &&
sudo install -m 644 deploy/webapps /etc/nginx/sites-available/webapps &&
sudo /usr/sbin/nginx -t &&
sudo systemctl reload nginx
```

要还原时，运行 `ls -t /etc/nginx/sites-available/webapps.bak.*`，选中切换前的备份。把下方的时间戳替换为实际值。

```bash
sudo cp -a /etc/nginx/sites-available/webapps.bak.时间戳 /etc/nginx/sites-available/webapps &&
sudo /usr/sbin/nginx -t && sudo systemctl reload nginx
```

### 2. 在 Aurorax 上转发一个端口

在 `~/.ssh/config` 的 `Host server` 段保留已有的 `HostName`、`User` 和 `ProxyJump wujie`，将这三个应用原来的 `LocalForward` 换成以下一行。其他用途的转发可以保留。

```sshconfig
    LocalForward 127.0.0.1:18080 127.0.0.1:80
```

关闭占用本地 18080 的旧连接，重新运行 `ssh server`，保持连接。Aurorax 的 18080 现在连接到 Server 的 80。

| 应用 | Aurorax 上的地址 | Server 上的来源 |
| --- | --- | --- |
| 博客 | [首页](http://127.0.0.1:18080/adoru-world/) · [系统信息](http://127.0.0.1:18080/adoru-world/api/v2/system/info) | `/var/www/adoru-world/` 和 FastAPI 8000 |
| 音准练习 | [Intone](http://127.0.0.1:18080/pratise-intonation/) | 现有的 `/var/www/pratise-intonation/` |
| 在线编辑器 | [code-server](http://127.0.0.1:18080/code-server/) | 8080，转发登录、静态资源及 WebSocket |

### 3. 验证与日常维护

在 Server 执行以下检查，预期依次返回 200、200、200、302。code-server 的重定向指向相对路径 `./login`，浏览器会保留 `/code-server/` 前缀。若博客 API 或编辑器返回 502，分别检查 8000、8080 上的服务。

```bash
for path in adoru-world/ adoru-world/api/v2/system/info pratise-intonation/ code-server/; do
    curl -sS -o /dev/null -w "%{http_code} $path\n" "http://127.0.0.1/$path"
done
```

在 Aurorax 确认三个应用可用后，若之前启动了独立 Nginx，可在 Server 执行 `systemctl --user stop adoru-nginx`。保留 `adoru-api` 和系统 Nginx。后续更新博客前端只需 `make build && sudo cp -R client/dist/. /var/www/adoru-world/`。系统 Nginx 直接读取构建产物。后端仍需独立启动。

### 访问范围

- 音准练习沿用现有网络访问范围。博客和编辑器的 Nginx 入口仅允许来自 Server 的 `127.0.0.1` 的内容请求，SSH 转发的目标请写成该地址。配置中的 `absolute_redirect off` 让补斜杠的跳转保留浏览器端口。
- code-server 自身的 `0.0.0.0:8080` 监听独立于 Nginx。若只需要代理访问，在 `~/.config/code-server/config.yaml` 中只改 `bind-addr: 127.0.0.1:8080`，保留认证。保存工作后运行 `sudo systemctl restart "code-server@$USER"`，再通过 `ss -ltn 'sport = :8080'` 核对。
- 三个路径属于[同一浏览器源](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Same-origin_policy)，请只在这里部署相互信任的应用。编辑器代理参考 [code-server 指南](https://coder.com/docs/code-server/guide) 和 [Nginx WebSocket 说明](https://nginx.org/en/docs/http/websocket.html)。

## 使用独立 Nginx

以下内容适用于暂时不修改系统 Nginx 的情况。两种方案选择一种，避免重复占用 Aurorax 的 18080。

### 日常访问

在 **Aurorax 本地终端**执行下面的命令，保持终端打开。浏览器访问[博客首页](http://127.0.0.1:18080/adoru-world/)。按 Ctrl+C 关闭转发。

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18080:127.0.0.1:18080 server
```

第一个 `127.0.0.1:18080` 是 Aurorax 的入口，第二个是 SSH 最终登录的 Server 上的 Nginx。Wujie 只负责 SSH 跳转。Nginx 提供网页，将 API 和上传文件转发到 Server 的 `127.0.0.1:8000`。浏览器通过同一地址访问所有内容，无需额外转发 8000 或修改跨域配置。

### 一次连接打开多个应用

在 Aurorax 的 `~/.ssh/config` 中找到现有的 `Host server`，保留 `HostName`、`User` 和 `ProxyJump wujie`，在该段内加入下面三行。已有的转发只保留一份。

```sshconfig
    LocalForward 127.0.0.1:18080 127.0.0.1:18080
    LocalForward 127.0.0.1:18081 127.0.0.1:80
    LocalForward 127.0.0.1:18082 127.0.0.1:8080
```

关闭之前单独开的转发，重新执行 `ssh server` 并保持连接。只想浏览网页时也可用 `ssh -N server`。两种方式选一个即可。

| Aurorax 浏览器地址 | Server 上的服务 |
| --- | --- |
| [博客](http://127.0.0.1:18080/adoru-world/) | 独立 Nginx，端口 18080 |
| [音准练习](http://127.0.0.1:18081/pratise-intonation/) | 系统 Nginx 的 `webapps`，端口 80 |
| [code-server](http://127.0.0.1:18082/) | code-server，端口 8080 |

同一个 `webapps` 站点下的其他路径共用 18081。例如以后在 80 端口添加 `/demo/`，直接访问 `http://127.0.0.1:18081/demo/` 即可。音准练习的路径是 `/pratise-intonation/`，请保留末尾的斜杠，避免现有 301 跳转丢掉本地端口。

运行 `ssh -G server` 可查看生效的 `localforward` 配置。如果某个本地端口被占用，只修改对应行左侧的端口和浏览器地址。

### Server 端启动

如果服务已经运行，直接使用上面的转发命令。重启虚拟机或用户服务退出后，在 Server 项目根目录执行以下两条命令。临时用户服务可以在 SSH 终端关闭后由用户服务管理器继续运行，未配置开机自启。

```bash
systemd-run --user --collect --unit=adoru-api --working-directory="$PWD" "$HOME/.local/bin/uv" run --directory server --locked uvicorn app.main:app --host 127.0.0.1 --port 8000
systemd-run --user --collect --unit=adoru-nginx --working-directory="$PWD" /usr/bin/make nginx
```

`make nginx` 使用 nvm 和 npm 构建前端，随后用[独立配置](../deploy/nginx-ssh.conf)启动 Nginx。它只监听本机，不修改系统 Nginx 的 80 端口站点。也可以在两个 Server 终端分别运行 `make api` 和 `make nginx`，让服务在前台运行。

- 检查服务用 `systemctl --user status adoru-api adoru-nginx`。查看日志用 `journalctl --user -u adoru-api -u adoru-nginx -n 30`。
- 前端更新后运行 `make build` 并刷新浏览器。后端更新后运行 `systemctl --user restart adoru-api`。
- 停止临时服务用 `systemctl --user stop adoru-nginx adoru-api`。开发时需要热更新，按[开发服务器转发指南](3_前端启动.md#通过-ssh-访问开发服务器)使用 5173。

### 无法打开时

1. 在 Server 运行 `curl -i http://127.0.0.1:18080/adoru-world/api/v2/system/info`。连接被拒绝时检查 Nginx 是否启动，502 时检查后端。返回 200 后再检查转发。
2. 在 Aurorax 执行 `ssh server` 确认跳转正常。普通 SSH 登录不会自动建立网页转发。运行带 `-L` 的命令后打开[系统信息](http://127.0.0.1:18080/adoru-world/api/v2/system/info)。
3. 如果 Aurorax 提示 `Address already in use`，只将 `-L` 后的第一个端口改为 19080，浏览器也改用 [19080](http://127.0.0.1:19080/adoru-world/)。Server 端口仍为 18080。
