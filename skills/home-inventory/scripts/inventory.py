#!/usr/bin/env python3
"""
家庭物品管理核心模块
"""

import os
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional


class HomeInventory:
    def __init__(self, data_dir: Optional[str] = None):
        if data_dir is None:
            data_dir = os.path.expanduser("~/.home_inventory")
        
        self.data_dir = Path(data_dir)
        self.images_dir = self.data_dir / "images"
        self.inventory_file = self.data_dir / "inventory.json"
        
        self._init_directories()
        self._init_inventory()
    
    def _init_directories(self):
        """初始化目录结构"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.images_dir.mkdir(parents=True, exist_ok=True)
    
    def _init_inventory(self):
        """初始化库存文件"""
        if not self.inventory_file.exists():
            initial_data = {
                "version": "1.0",
                "items": []
            }
            self._save_inventory(initial_data)
    
    def _load_inventory(self) -> Dict:
        """加载库存数据"""
        with open(self.inventory_file, "r", encoding="utf-8") as f:
            return json.load(f)
    
    def _save_inventory(self, data: Dict):
        """保存库存数据"""
        with open(self.inventory_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def add_item(self, 
                 name: str,
                 category: str,
                 location: str,
                 image_path: Optional[str] = None,
                 ai_description: Optional[str] = None,
                 purchase_date: Optional[str] = None,
                 expiry_date: Optional[str] = None,
                 price: Optional[float] = None,
                 notes: Optional[str] = None) -> Dict:
        """
        添加新物品
        
        Args:
            name: 物品名称
            category: 分类
            location: 存放位置
            image_path: 图片路径（如果是本地文件，会复制到images目录）
            ai_description: AI识别描述
            purchase_date: 购买日期
            expiry_date: 保质期
            price: 价格
            notes: 备注
        
        Returns:
            创建的物品数据
        """
        data = self._load_inventory()
        
        # 处理图片
        saved_image_path = None
        if image_path and os.path.exists(image_path):
            import shutil
            ext = os.path.splitext(image_path)[1]
            new_filename = f"{uuid.uuid4()}{ext}"
            dest_path = self.images_dir / new_filename
            shutil.copy2(image_path, dest_path)
            saved_image_path = f"images/{new_filename}"
        
        item = {
            "id": str(uuid.uuid4()),
            "name": name,
            "category": category,
            "location": location,
            "purchase_date": purchase_date,
            "expiry_date": expiry_date,
            "price": price,
            "notes": notes,
            "image_path": saved_image_path,
            "ai_description": ai_description,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        data["items"].append(item)
        self._save_inventory(data)
        
        return item
    
    def search_items(self, keyword: str) -> List[Dict]:
        """搜索物品"""
        data = self._load_inventory()
        keyword = keyword.lower()
        
        results = []
        for item in data["items"]:
            if (keyword in item["name"].lower() or
                keyword in item["category"].lower() or
                keyword in item["location"].lower() or
                (item["notes"] and keyword in item["notes"].lower())):
                results.append(item)
        
        return results
    
    def get_items_by_category(self, category: str) -> List[Dict]:
        """按分类获取物品"""
        data = self._load_inventory()
        return [item for item in data["items"] if item["category"] == category]
    
    def get_all_categories(self) -> List[str]:
        """获取所有分类"""
        return ["衣服", "鞋包", "图书", "药品", "化妆品", "家电", "食品调料"]
    
    def get_expiring_items(self, days: int = 30) -> List[Dict]:
        """获取即将过期的物品"""
        from datetime import datetime, timedelta
        
        data = self._load_inventory()
        now = datetime.now()
        threshold = now + timedelta(days=days)
        
        expiring = []
        for item in data["items"]:
            if item.get("expiry_date"):
                try:
                    expiry = datetime.fromisoformat(item["expiry_date"])
                    if expiry <= threshold:
                        item_copy = item.copy()
                        item_copy["days_until_expiry"] = (expiry - now).days
                        expiring.append(item_copy)
                except:
                    pass
        
        expiring.sort(key=lambda x: x["days_until_expiry"])
        return expiring
    
    def delete_item(self, item_id: str) -> bool:
        """删除物品"""
        data = self._load_inventory()
        
        for i, item in enumerate(data["items"]):
            if item["id"] == item_id:
                # 删除图片
                if item.get("image_path"):
                    image_path = self.data_dir / item["image_path"]
                    if image_path.exists():
                        image_path.unlink()
                
                # 删除物品
                data["items"].pop(i)
                self._save_inventory(data)
                return True
        
        return False
    
    def get_item(self, item_id: str) -> Optional[Dict]:
        """获取单个物品"""
        data = self._load_inventory()
        for item in data["items"]:
            if item["id"] == item_id:
                return item
        return None
    
    def update_item(self, item_id: str, **kwargs) -> Optional[Dict]:
        """更新物品"""
        data = self._load_inventory()
        
        for item in data["items"]:
            if item["id"] == item_id:
                allowed_fields = ["name", "category", "location", 
                                  "purchase_date", "expiry_date", 
                                  "price", "notes"]
                
                for key, value in kwargs.items():
                    if key in allowed_fields:
                        item[key] = value
                
                item["updated_at"] = datetime.now().isoformat()
                self._save_inventory(data)
                return item
        
        return None


def main():
    """测试函数"""
    inventory = HomeInventory()
    
    print("所有分类:", inventory.get_all_categories())
    
    # 测试添加
    item = inventory.add_item(
        name="测试物品",
        category="食品调料",
        location="厨房",
        expiry_date="2025-12-31"
    )
    print("添加物品:", item["id"])
    
    # 测试搜索
    results = inventory.search_items("测试")
    print("搜索结果:", len(results))
    
    # 测试过期提醒
    expiring = inventory.get_expiring_items(365)
    print("即将过期:", len(expiring))
    
    # 测试删除
    inventory.delete_item(item["id"])
    print("删除完成")


if __name__ == "__main__":
    main()
