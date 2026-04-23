---
name: wechat-materials-cleanup
description: 微信公众号素材管理工具。用于清理微信素材库（删除无用素材、只保留封面图）、查询素材列表。当用户提到"清理微信素材"、"删除微信素材"、"清理公众号素材"、"删除无用素材"时使用。
---

# 微信公众号素材清理

## 功能

1. **列出所有素材** — 查看图片/视频/音频素材
2. **清理素材** — 删除除封面外的所有素材，只保留封面
3. **批量删除** — 一次性删除大量无用素材

## 配置

配置文件路径：`~/.openclaw/config.json`

```json
{
  "wechat": {
    "app_id": "wx...",
    "app_secret": "..."
  }
}
```

封面 media_id 从 `ai-news-v10` 或 `ai-news-v11` 的 `DEFAULT_CONFIG` 中获取，key 为 `wechat_thumb_media_id`。

## 使用流程

### 1. 列出素材

```python
import requests

APP_ID = "wx..."
APP_SECRET = "..."

resp = requests.get(f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={APP_ID}&secret={APP_SECRET}", timeout=10).json()
token = resp.get("access_token")

url = "https://api.weixin.qq.com/cgi-bin/material/batchget_material"
data = {"type": "image", "offset": 0, "count": 20}
r = requests.post(f"{url}?access_token={token}", json=data, timeout=10).json()
```

### 2. 删除单个素材

```python
url = "https://api.weixin.qq.com/cgi-bin/material/del_material"
r = requests.post(f"{url}?access_token={token}", json={"media_id": "..."}, timeout=10).json()
# 返回 {"errcode": 0, "errmsg": "ok"} 表示成功
```

### 3. 完整清理流程

1. 获取所有素材列表
2. 筛选出要保留的封面 media_id
3. 逐个删除其他素材
4. 限速：每请求间隔 0.5 秒

## 执行脚本

直接运行 `scripts/cleanup.py`，会先列出素材，确认后批量删除。

```bash
python3 scripts/cleanup.py
```

## 注意事项

- 封面 media_id 从 `wechat_thumb_media_id` 配置获取
- 删除是永久操作，不可恢复
- 建议先列出素材确认后再删除
- 批量删除时加 0.5 秒间隔避免触发限流
