# AI Daily News

每日 AI 新闻自动推送机器人

## 功能

- 🤖 自动抓取 AI 行业新闻
- 📅 每天定时运行
- 📤 推送到飞书/Telegram

## 配置

### 1. 克隆仓库

```bash
git clone https://github.com/Ryan-J-MAX/ai-daily-news.git
cd ai-daily-news
```

### 2. 配置飞书 Webhook

在 GitHub 仓库 Settings → Secrets → Actions 中添加：

- `FEISHU_WEBHOOK`: 飞书机器人 webhook 地址

获取飞书 webhook：
1. 打开飞书群 → 设置 → 群机器人
2. 添加机器人 → 选择"自定义机器人"
3. 复制 webhook 地址

### 3. 触发推送

手动触发 workflow：
```bash
gh workflow run daily-news.yml
```

或等待定时触发（每天 9:00 UTC）

## 新闻来源

- 机器之心
- 36kr AI
- TechCrunch AI

## License

MIT
