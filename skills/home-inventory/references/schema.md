# 数据结构定义

## inventory.json 结构

```json
{
  "version": "1.0",
  "items": [
    {
      "id": "uuid-string",
      "name": "物品名称",
      "category": "衣服|鞋包|图书|药品|化妆品|家电|食品调料",
      "location": "存放位置",
      "purchase_date": "2024-01-01",
      "expiry_date": "2025-01-01",
      "price": 99.9,
      "notes": "备注信息",
      "image_path": "images/xxx.jpg",
      "ai_description": "AI生成的物品描述",
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T00:00:00"
    }
  ]
}
```

## 字段说明

### 通用字段（所有物品）
- `id` - 唯一标识符（UUID）
- `name` - 物品名称
- `category` - 分类，必须是以下之一：
  - 衣服
  - 鞋包
  - 图书
  - 药品
  - 化妆品
  - 家电
  - 食品调料
- `location` - 存放位置
- `purchase_date` - 购买日期（可选）
- `price` - 价格（可选）
- `notes` - 备注（可选）
- `image_path` - 图片相对路径
- `ai_description` - AI 识别生成的描述
- `created_at` - 创建时间
- `updated_at` - 更新时间

### 分类特有字段
- 药品、食品调料：`expiry_date` - 保质期（必填）
- 其他分类：`expiry_date` - 可选
