# GitHub AI 热门项目日报

每天北京时间 9:00 自动推送热门 AI 项目到飞书。

## 推送内容

- 🔥 本周新星：最近 7 天新创建、star 增长快的 AI 项目
- 📈 活跃老牌项目：star 1000+ 且近 24h 有更新的 AI 项目

## 部署

1. Fork 或创建 GitHub 仓库
2. 在 Settings → Secrets and variables → Actions 中添加：
   - `FEISHU_APP_ID`
   - `FEISHU_APP_SECRET`
   - `FEISHU_OPEN_ID`
3. 推送代码，GitHub Actions 会自动每天执行

手动触发：Actions → Daily AI Trending Push → Run workflow
