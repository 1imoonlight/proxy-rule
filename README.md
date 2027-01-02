# proxy-rule

自用代理规则集、自动同步的 `no-resolve` IP 规则集，以及 Loon 每日签到插件。

## 目录结构

```text
rule/                     手动维护的域名规则集
rule/noresolve/           由 GitHub Actions 自动同步并补全 no-resolve 的 IP 规则集
script/                   Loon 插件（.lpx）与配套 Cookie 抓取 / 签到脚本
.github/scripts/          规则同步与校验脚本
.github/workflows/        定时同步与自动校验工作流
```

## 规则集列表

所有规则均通过 GitHub Raw 地址订阅（前缀：`https://raw.githubusercontent.com/1imoonlight/proxy-rule/refs/heads/main/`）：

| 文件 | 用途 | 备注 |
| --- | --- | --- |
| `rule/direct.list` | 自定义直连域名 | 供 Surge / mihomo / Loon 共同引用 |
| `rule/wechat.list` | 微信直连域名 | 精简后的纯微信域名，去除冗余 IP 关键字与重叠子域 |
| `rule/proxy.list` | 自定义代理域名 | — |
| `rule/work.list` | 工作相关直连域名 | 包含 JetBrains、阿里云中国区等 |
| `rule/ai-additional.list` | AI 规则补充集 | 补充上游 AI 规则集未收录或需固定走 AI 策略组的域名 |
| `rule/emby-diect.list` | Emby 直连域名 | `diect` 为历史拼写，为兼容已有订阅链接暂不重命名 |
| `rule/emby-proxy.list` | Emby 代理域名 | — |
| `rule/noresolve/cnip.list` | 中国大陆 IP（含 `no-resolve`） | 同步自 `DustinWin/geoip` |
| `rule/noresolve/privateip.list` | 局域网 / 保留 IP（含 `no-resolve`） | 同步自 `DustinWin/geoip` |
| `rule/noresolve/telegramip.list` | Telegram IP（含 `no-resolve`） | 同步自 `DustinWin/geoip` |

> [!NOTE]
> `rule/noresolve/` 每日由 [`sync-ip-rules.yml`](.github/workflows/sync-ip-rules.yml) 自动拉取 `DustinWin/geoip` 发布产物，逐行补齐 `no-resolve` 并做格式、去重与骤降校验后提交。

## Loon 签到插件

插件均使用 MITM 在 Safari 访问对应站点时抓取登录态，并错峰执行每日签到：

| 插件 | 站点 | 定时时间 | 说明 |
| --- | --- | --- | --- |
| `script/dian115.lpx` | `m.dian115.com` | 每天 `09:00` | MADOW 普通签到（纯 JS 实现 ECDSA P-256 签名） |
| `script/glados.lpx` | `glados.cloud` | 每天 `09:03` | GLaDOS 签到并查询剩余天数 |
| `script/nodeseek.lpx` | `www.nodeseek.com` | 每天 `09:06` | NodeSeek 随机鸡腿签到（纯 JS SHA-1 + `refract-key` 协商） |

订阅 URL 格式：`https://raw.githubusercontent.com/1imoonlight/proxy-rule/refs/heads/main/script/<name>.lpx`

## 本地校验

修改规则或脚本后，可执行与 CI（[`check.yml`](.github/workflows/check.yml)）相同的检查：

```bash
python3 .github/scripts/check-rules.py
for f in script/*.js; do node --check "$f"; done
bash -n .github/scripts/sync-ip-rules.sh
```

> [!TIP]
> 本仓库当前为 **Public**，不含 Cookie/密钥，但包含私人 Emby 与工作相关域名。若后续希望隐藏域名清单，可将仓库改为 Private 并为客户端订阅配置 GitHub Token。
