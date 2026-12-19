# 通过 SSH 跳板访问博客

Aurorax 已配置 `Host server` 和 `ProxyJump wujie`，能用 `ssh server` 登录虚拟机即可沿用现有配置。跳板机和虚拟机的 IP 只需在 Aurorax 的 SSH 配置中维护。

## 日常访问

在 **Aurorax 本地终端**执行下面的命令，保持终端打开。浏览器访问[博客首页](http://127.0.0.1:18080/adoru-world/)。按 Ctrl+C 关闭转发。

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18080:127.0.0.1:18080 server
```

第一个 `127.0.0.1:18080` 是 Aurorax 的入口，第二个是 SSH 最终登录的 Server 上的 Nginx。Wujie 只负责 SSH 跳转。Nginx 提供网页，将 API 和上传文件转发到 Server 的 `127.0.0.1:8000`。浏览器通过同一地址访问所有内容，无需额外转发 8000 或修改跨域配置。

## 一次连接打开多个应用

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

## Server 端启动

如果服务已经运行，直接使用上面的转发命令。重启虚拟机或用户服务退出后，在 Server 项目根目录执行以下两条命令。临时用户服务可以在 SSH 终端关闭后由用户服务管理器继续运行，未配置开机自启。

```bash
systemd-run --user --collect --unit=adoru-api --working-directory="$PWD" "$HOME/.local/bin/uv" run --directory server --locked uvicorn app.main:app --host 127.0.0.1 --port 8000
systemd-run --user --collect --unit=adoru-nginx --working-directory="$PWD" /usr/bin/make nginx
```

`make nginx` 使用 nvm 和 npm 构建前端，随后用[独立配置](../deploy/nginx-ssh.conf)启动 Nginx。它只监听本机，不修改系统 Nginx 的 80 端口站点。也可以在两个 Server 终端分别运行 `make api` 和 `make nginx`，让服务在前台运行。

- 检查服务用 `systemctl --user status adoru-api adoru-nginx`。查看日志用 `journalctl --user -u adoru-api -u adoru-nginx -n 30`。
- 前端更新后运行 `make build` 并刷新浏览器。后端更新后运行 `systemctl --user restart adoru-api`。
- 停止临时服务用 `systemctl --user stop adoru-nginx adoru-api`。开发时需要热更新，按[开发服务器转发指南](3_前端启动.md#通过-ssh-访问开发服务器)使用 5173。

## 无法打开时

1. 在 Server 运行 `curl -i http://127.0.0.1:18080/adoru-world/api/v2/system/info`。连接被拒绝时检查 Nginx 是否启动，502 时检查后端。返回 200 后再检查转发。
2. 在 Aurorax 执行 `ssh server` 确认跳转正常。普通 SSH 登录不会自动建立网页转发。运行带 `-L` 的命令后打开[系统信息](http://127.0.0.1:18080/adoru-world/api/v2/system/info)。
3. 如果 Aurorax 提示 `Address already in use`，只将 `-L` 后的第一个端口改为 19080，浏览器也改用 [19080](http://127.0.0.1:19080/adoru-world/)。Server 端口仍为 18080。
