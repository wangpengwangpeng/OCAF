import os
import shutil
from pathlib import Path

# 源目录
SOURCE_DIR = Path(r"C:\Users\wangp\ocaf\core\skills_registry\pending")

# 目标目录
TARGET_DIR = Path(r"C:\Users\wangp\AppData\Roaming\openclaw\skills")

# 创建目标目录
TARGET_DIR.mkdir(parents=True, exist_ok=True)

# 复制所有skills
for skill_dir in SOURCE_DIR.iterdir():
    if skill_dir.is_dir():
        target_skill_dir = TARGET_DIR / skill_dir.name
        target_skill_dir.mkdir(parents=True, exist_ok=True)
        
        for file in ['index.js', 'skill.yaml', 'package.json']:
            src = skill_dir / file
            if src.exists():
                shutil.copy2(src, target_skill_dir / file)
                print(f"Copied: {skill_dir.name}/{file}")

print(f"\nDeployed to: {TARGET_DIR}")
