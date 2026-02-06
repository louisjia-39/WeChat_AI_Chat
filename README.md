# WeChat AI 女友

这是一个基于 **Wechaty + 大模型** 的“AI 女友”示例工程，满足：

- ✅ 在微信上抓取用户消息
- ✅ 被动回复 + 主动发送消息
- ✅ 长期记忆（SQLite 保存 + 自动摘要）
- ✅ Personality 可配置

> **注意**：微信登录与消息收发能力由 Wechaty 及其 Puppet 提供，需配置对应 Token。

## 功能效果概览

- **被动回复**：当用户发来消息时，机器人读取长期记忆与最近上下文，生成带人格的回复。
- **主动发消息**：支持命令行入队主动消息（发给指定好友）。
- **长期记忆**：每个联系人独立的历史消息 + 摘要长期记忆。
- **可改人格**：修改 `config.json` 中的 `persona` 字段即可改变语气、性格与背景设定。

## 目录结构

```
.
├── app/
│   ├── config.py
│   ├── llm.py
│   ├── main.py
│   ├── memory.py
│   └── wechat_bot.py
├── config.json
├── requirements.txt
└── README.md
```

## 部署方法（中文）

### 1) 安装依赖

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) 配置 Wechaty

需要准备 Wechaty Puppet 的 Token（例如 `wechaty-puppet-service`）：

```bash
export WECHATY_PUPPET_SERVICE_TOKEN=你的token
```

### 3) 配置大模型

本项目默认使用 **OpenAI 兼容接口**：

```bash
export LLM_API_BASE=https://api.openai.com/v1
export LLM_API_KEY=你的key
export LLM_MODEL=gpt-4o-mini
```

### 4) 配置人格

修改 `config.json`：

```json
{
  "persona": "你是一个温柔、会撒娇、乐于倾听的AI女友，说话风格可爱亲密。"
}
```

### 5) 运行机器人

```bash
python -m app.main
```

### 6) 主动发消息

```bash
python -m app.main send --to "好友备注或昵称" --text "早安呀，今天也要开心～"
```

## 说明

- **长期记忆**：所有聊天记录与摘要保存在 `data/memory.db`。
- **隐私**：请自行妥善保管 API Key 与 Token。
- **商用**：请遵守微信与 Wechaty 相关服务条款。
