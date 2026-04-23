#!/usr/bin/env python3
"""
微信公众号素材清理脚本
1. 列出所有素材
2. 删除除封面外的所有素材
"""
import json
import time
from pathlib import Path
import requests


def load_wechat_config():
    """从配置文件读取微信配置"""
    config_path = Path.home() / ".openclaw" / "config.json"
    with open(config_path) as f:
        config = json.load(f)
    return config["wechat"]["app_id"], config["wechat"]["app_secret"]


def get_thumb_media_id():
    """从 ai-news-v10/v11 获取封面 media_id"""
    import re
    for skill_path in [
        Path.home() / ".openclaw" / "workspace" / "skills" / "ai-news-v11" / "scripts" / "main.py",
        Path.home() / ".openclaw" / "workspace" / "skills" / "ai-news-v10" / "scripts" / "main.py",
    ]:
        if skill_path.exists():
            content = skill_path.read_text()
            m = re.search(r'wechat_thumb_media_id["\s:]+["\']([^"\']+)["\']', content)
            if m:
                return m.group(1)
    raise FileNotFoundError("未找到 wechat_thumb_media_id")


def get_access_token(app_id, app_secret):
    resp = requests.get(
        f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={app_id}&secret={app_secret}",
        timeout=10
    ).json()
    return resp.get("access_token")


def list_materials(token, material_type="image", offset=0, count=20):
    url = f"https://api.weixin.qq.com/cgi-bin/material/batchget_material?access_token={token}"
    return requests.post(url, json={"type": material_type, "offset": offset, "count": count}, timeout=10).json()


def delete_material(token, media_id):
    url = f"https://api.weixin.qq.com/cgi-bin/material/del_material?access_token={token}"
    return requests.post(url, json={"media_id": media_id}, timeout=10).json()


def main():
    # 加载配置
    app_id, app_secret = load_wechat_config()
    keep_media_id = get_thumb_media_id()

    print(f"封面 media_id: {keep_media_id}\n")

    # 获取 token
    token = get_access_token(app_id, app_secret)
    if not token:
        print("获取 access_token 失败")
        return

    print("获取到 access_token\n")

    # 列出所有图片素材
    print("=" * 50)
    print("正在获取素材列表...")
    print("=" * 50)

    all_items = []
    offset = 0
    while True:
        result = list_materials(token, "image", offset, 20)
        items = result.get("item", [])
        total_count = result.get("total_count", 0)

        if not items:
            break

        for item in items:
            item["type"] = "image"
            all_items.append(item)

        print(f"\n图片素材 (已加载 {len(all_items)}/{total_count})")

        offset += len(items)
        if offset >= total_count:
            break

    print(f"\n总共: {len(all_items)} 张图片")

    # 分类
    to_keep = [i for i in all_items if i.get("media_id") == keep_media_id]
    to_delete = [i for i in all_items if i.get("media_id") != keep_media_id]

    print(f"将保留: {len(to_keep)} 张")
    print(f"将删除: {len(to_delete)} 张")

    # 显示保留的
    if to_keep:
        print(f"\n✅ 保留封面: {to_keep[0].get('name', 'cover.jpg')}")
        print(f"   media_id: {keep_media_id}")

    if not to_delete:
        print("\n没有需要删除的素材")
        return

    # 确认
    print("\n" + "=" * 50)
    confirm = input(f"确认删除 {len(to_delete)} 个素材？(y/N): ").strip().lower()
    if confirm != "y":
        print("取消删除")
        return

    # 开始删除
    print("\n开始删除...")
    success = 0
    fail = 0

    for i, item in enumerate(to_delete, 1):
        mid = item["media_id"]
        name = item.get("name", "")[:25]

        result = delete_material(token, mid)

        if result.get("errmsg") == "ok":
            success += 1
            print(f"  [{i}/{len(to_delete)}] ✅ {name}")
        else:
            fail += 1
            print(f"  [{i}/{len(to_delete)}] ❌ {name} - {result}")

        time.sleep(0.5)

    print("\n" + "=" * 50)
    print(f"删除完成: 成功 {success}, 失败 {fail}")


if __name__ == "__main__":
    main()
