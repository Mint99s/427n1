# -*- coding: utf-8 -*-
"""
坦克大战游戏 - 入口文件
经典街机游戏重制版
"""
import os
import sys

# 检查并生成素材
def check_and_generate_assets():
    """检查素材是否存在，如果不存在则生成"""
    from config import ASSETS_DIR, TANKS_DIR, BULLETS_DIR, WALLS_DIR, MAPS_DIR
    
    # 检查关键目录是否存在且有文件
    need_generate = False
    
    # 检查坦克目录
    if not os.path.exists(TANKS_DIR) or len(os.listdir(TANKS_DIR)) == 0:
        need_generate = True
    
    # 检查地图目录
    if not os.path.exists(MAPS_DIR) or len(os.listdir(MAPS_DIR)) == 0:
        need_generate = True
    
    if need_generate:
        print("正在生成游戏素材...")
        try:
            from asset_generator import AssetGenerator, generate_map_files
            generator = AssetGenerator()
            generator.generate_all_assets()
            generate_map_files()
            print("素材生成完成！")
        except Exception as e:
            print(f"素材生成失败: {e}")
            import traceback
            traceback.print_exc()

def main():
    """主函数"""
    # 首先生成素材
    check_and_generate_assets()
    
    # 导入游戏并运行
    from game import Game
    
    print("=" * 50)
    print("        坦克大战 - 经典街机游戏")
    print("=" * 50)
    print()
    print("操作说明:")
    print("  方向键 / WASD - 移动坦克")
    print("  空格键 / J键   - 发射子弹")
    print("  ESC键          - 暂停/返回")
    print("  Enter键        - 确认/开始")
    print()
    print("游戏目标:")
    print("  1. 消灭所有敌人")
    print("  2. 击败Boss通关")
    print("  3. 保护基地不被摧毁")
    print()
    print("=" * 50)
    print("正在启动游戏...")
    print()
    
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"游戏运行出错: {e}")
        import traceback
        traceback.print_exc()
        input("\n按回车键退出...")
        sys.exit(1)

if __name__ == "__main__":
    main()
