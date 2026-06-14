# TikTokFlow AI Agent

## Agent 名称

TikTokFlow AI Agent

## Agent 目标

帮助跨境新手卖家把产品信息、目标市场和候选趋势转化为一份可审核、可执行的 TikTok 短视频内容包。

## Agent 集成的 Skill

本 Agent 集成 `generate-tiktok-content-brief` Skill。

Skill 负责完成：

1. 读取产品品类、目标市场、产品描述、核心卖点和内容风格。
2. 使用候选趋势数据生成内容机会评分。
3. 输出 Top 5 内容机会。
4. 为最高分机会生成三条短视频创意。
5. 输出 Hook、脚本、分镜、字幕、文案、标签、CTA 和拍摄清单。
6. 生成内容风险提示与人工审核清单。

## Demo 入口

打开以下文件即可运行交互式演示：

```text
demo/index.html
```

该 Demo 是一个无需后端服务的本地网页原型，适合半决赛提交和评审快速体验。

## 固定 Replay

为方便评审复核，仓库提供一份固定 dry-run replay：

```powershell
python scripts\dry_run.py --output examples\thermos-sea-output.json
```

该 replay 使用“户外大容量保温杯进入东南亚市场”作为样例商品，完整输出：

- 产品输入
- 人工整理的候选趋势样本
- Top 5 内容机会
- 3 条短视频脚本
- 风险提示
- 人工审核清单
- 验证评分样例

该样例只是固定测试用例，不限制 Agent 只能处理该商品。

## 官方算力接入

赛事官方提供的算力端点为 OpenAI Chat Completions 兼容接口。本仓库已提供大模型调用脚本：

```powershell
$env:APP_KEY="赛事官方 APP_KEY"
$env:MODEL_ID="glm-5.1"
$env:AI_BASE_URL="https://ai.synnovator.com/v1"
python scripts\llm_run.py --output examples\thermos-sea-llm-output.json
```

该脚本读取同一份样例输入和候选趋势数据，调用官方模型生成结构化内容包。若未配置 `APP_KEY` 或 `MODEL_ID`，脚本会明确报错，不会伪造模型输出。

也可以启动本地演示链接：

```powershell
python server.py
```

```text
http://127.0.0.1:8000/demo/
```

API Key 填写位置推荐使用项目根目录的 `.env` 文件：

```text
APP_KEY=赛事官方 APP_KEY
MODEL_ID=glm-5.1
AI_BASE_URL=https://ai.synnovator.com/v1
```

不要把 `APP_KEY` 写进 `demo/index.html` 或任何前端代码。

## 公网演示部署

公网可点击版本位于：

```text
deploy/vercel
```

该版本把前端放在 `public/index.html`，把 GLM-5.1 调用放在 `api/generate.js`。部署到 Vercel 后，评审可直接打开 Vercel URL 使用 Demo。

Vercel 环境变量：

```text
APP_KEY=赛事官方 APP_KEY
MODEL_ID=glm-5.1
AI_BASE_URL=https://ai.synnovator.com/v1
```

## Agent 交互方式

用户在左侧输入：

- 产品品类
- 目标市场
- 产品名称
- 产品描述
- 三个核心卖点
- 内容风格
- 可用素材

点击“生成内容包”后，Agent 在右侧输出：

- 产品与受众摘要
- Top 5 内容机会评分表
- 三条短视频创意方案
- 内容风险提示
- 人工审核清单
- 可导出的 JSON 结果

## 当前 Prototype 边界

当前 Agent 使用演示趋势数据验证工作流，不代表 TikTok 实时趋势。

候选趋势来源为人工整理样本，参考公开短视频常见内容形式、TikTok Creative Center 可见内容类别和跨境卖家常见选题经验；不包含 TikTok 官方 API 或第三方 API 抓取数据。

当前版本不包含：

- 未经授权的 TikTok 实时数据抓取
- 自动视频剪辑
- 自动发布到 TikTok
- 对播放量、粉丝增长或销售结果的保证

## 为什么满足半决赛要求

半决赛要求提交完整、有效、可运行的 Agents，并整合 Skills 进行产品演示。本仓库提供：

- `SPECS.md`：项目提案与评测标准
- `generate-tiktok-content-brief/`：可上传 Skill
- `demo/index.html`：可交互 Agent Demo
- `server.py`：本地演示服务和官方算力代理
- `scripts/dry_run.py`：固定 replay 脚本
- `scripts/llm_run.py`：官方算力调用脚本
- `examples/thermos-sea-output.json`：可复核样例输出
- `AGENT.md`：Agent 说明与运行方式

评审可以直接打开 Demo，输入任意产品信息，查看 Agent 如何调用 Skill 工作流生成内容机会和短视频内容包。
