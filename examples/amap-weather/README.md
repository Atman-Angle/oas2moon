# 高德天气真实 API 示例

这个示例使用高德 Web 服务天气查询 API，验证 `oas2moon` 生成的 SDK 能够：

- 使用 query API key 认证；
- 编码必填和可选 query 参数；
- 发起真实 HTTPS GET 请求；
- 将 JSON 响应解码为生成的 MoonBit 类型；
- 对实况和预报响应断言成功状态，并检查预报城市和至少一条逐日预报。

CI 通过 `python -m pytest tests/test_amap_integration.py -q` 启动本地严格
HTTP 服务。服务端校验两次 GET、路径、`city`、`extensions`、`output`
和查询参数中的测试 Key，并断言请求没有认证头或请求体。测试核对实际解码的
城市、天气、温度和逐日预报字段，另验证空预报会使消费者失败。

## 准备

在高德开放平台创建 Web 服务 Key，然后仅在当前 PowerShell 会话设置环境变量：

```powershell
$env:AMAP_KEY = "在本机粘贴你的 Key"
```

不要把 Key 写入 OpenAPI 文件、提交记录或聊天消息。

## 生成、检查并调用 API

在仓库根目录设置 Key 后运行脚本。脚本会生成 SDK、运行 `moon fmt` 与
`moon check`，再通过 HTTPS 请求实况和预报并打印天气记录。

```powershell
pwsh -NoProfile -File examples/amap-weather/run.ps1
```

`local/` 保存生成产物并已加入 `.gitignore`。真实服务冒烟测试依赖用户提供的
Key，脚本退出码为 0 表示本次调用通过上述断言。

## 接口来源

- [高德天气查询文档](https://lbs.amap.com/api/webservice/guide/api/weatherinfo)
- Endpoint: `https://restapi.amap.com/v3/weather/weatherInfo`
- 必填参数：`city`、`key`
- `extensions=base` 返回实况 `lives`，`extensions=all` 返回预报
  `forecasts[].casts[]`。示例两次请求都显式指定 `output=JSON`。

真实测试记录应填写在 `local/EXTERNAL_API_TEST.md`，不要复制到仓库。
