#!/usr/bin/env python3
"""
图片识别模块 - 使用 Doubao 大模型进行图片识别
注意：这个模块需要用户提供图片，然后通过对话让 AI 来识别
"""

import os
import base64
from pathlib import Path
from typing import Dict, Optional, Tuple


class ImageRecognizer:
    """图片识别器 - 用于生成提示词和解析识别结果"""
    
    CATEGORIES = ["衣服", "鞋包", "图书", "药品", "化妆品", "家电", "食品调料"]
    
    def __init__(self):
        pass
    
    def generate_recognition_prompt(self, image_path: str) -> str:
        """
        生成图片识别提示词
        
        Args:
            image_path: 图片路径
        
        Returns:
            提示词文本
        """
        categories_str = "、".join(self.CATEGORIES)
        
        prompt = f"""请帮我识别这张家庭物品的图片，并按以下格式返回信息：

1. 物品名称：（简短描述，如"蓝色T恤"、"感冒灵颗粒"）
2. 分类：（从以下选择：{categories_str}）
3. 物品描述：（详细描述这个物品的外观、特点等）
4. 建议存放位置：（比如"衣柜上层"、"药箱"、"厨房橱柜"）
5. 是否需要保质期：（是/否，药品和食品调料选是）

请直接按以上格式返回，不要添加其他内容。"""
        
        return prompt
    
    def parse_recognition_result(self, ai_response: str) -> Dict:
        """
        解析 AI 返回的识别结果
        
        Args:
            ai_response: AI 的回复文本
        
        Returns:
            解析后的字典
        """
        result = {
            "name": None,
            "category": None,
            "description": None,
            "suggested_location": None,
            "needs_expiry": False
        }
        
        lines = ai_response.strip().split("\n")
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if "物品名称" in line or "1." in line:
                result["name"] = self._extract_value(line)
            elif "分类" in line or "2." in line:
                category = self._extract_value(line)
                # 匹配最接近的分类
                result["category"] = self._match_category(category)
            elif "物品描述" in line or "3." in line:
                result["description"] = self._extract_value(line)
            elif "存放位置" in line or "4." in line:
                result["suggested_location"] = self._extract_value(line)
            elif "保质期" in line or "5." in line:
                value = self._extract_value(line)
                result["needs_expiry"] = "是" in value or "需要" in value
        
        return result
    
    def _extract_value(self, line: str) -> str:
        """提取冒号后的值"""
        if ":" in line:
            return line.split(":", 1)[1].strip()
        elif "：" in line:
            return line.split("：", 1)[1].strip()
        else:
            # 尝试去掉序号
            for prefix in ["1.", "2.", "3.", "4.", "5."]:
                if line.startswith(prefix):
                    return line[len(prefix):].strip()
            return line
    
    def _match_category(self, text: str) -> str:
        """匹配最接近的分类"""
        text = text.lower()
        
        category_keywords = {
            "衣服": ["衣服", "服装", "衣", "t恤", "衬衫", "裤子", "裙子", "外套", "上衣"],
            "鞋包": ["鞋", "包", "包包", "鞋子", "靴子", "运动鞋", "背包", "手提包"],
            "图书": ["书", "图书", "书籍", "杂志", "绘本", "小说"],
            "药品": ["药", "药品", "胶囊", "药片", "冲剂", "软膏", "医药"],
            "化妆品": ["化妆", "护肤", "面霜", "口红", "香水", "洗面奶", "面膜"],
            "家电": ["家电", "电器", "电视", "冰箱", "洗衣机", "空调", "风扇", "电饭煲"],
            "食品调料": ["食品", "调料", "食物", "零食", "饮料", "酱油", "醋", "盐", "糖"]
        }
        
        for category, keywords in category_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    return category
        
        # 默认返回
        return "衣服"
    
    def encode_image_to_base64(self, image_path: str) -> Optional[str]:
        """将图片编码为 base64（如果需要通过 API 发送）"""
        try:
            with open(image_path, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
        except Exception as e:
            print(f"编码图片失败: {e}")
            return None


def main():
    """测试函数"""
    recognizer = ImageRecognizer()
    
    print("测试提示词生成:")
    prompt = recognizer.generate_recognition_prompt("test.jpg")
    print(prompt)
    print("\n" + "="*50 + "\n")
    
    print("测试结果解析:")
    sample_response = """1. 物品名称：感冒灵颗粒
2. 分类：药品
3. 物品描述：一盒感冒灵颗粒，包装为黄色和绿色，是常见的感冒药
4. 建议存放位置：药箱
5. 是否需要保质期：是"""
    
    result = recognizer.parse_recognition_result(sample_response)
    print(result)


if __name__ == "__main__":
    main()
