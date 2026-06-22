import sys
import os
import ragas

print(f"Python: {sys.executable}")
print(f"RAGAS: {ragas.__version__}")
print(f"RAGAS位置: {ragas.__file__}")

# 查找site-packages
import site
print(f"\nSite-packages:")
for sp in site.getsitepackages():
    print(f"  {sp}")

# 检查用户site-packages
user_site = site.getusersitepackages()
print(f"\n用户Site-packages: {user_site}")
print(f"用户Site-packages存在: {os.path.exists(user_site)}")

# 查找所有ragas相关文件
import glob
print("\n搜索RAGAS文件:")
for pattern in [
    f"{ragas.__path__[0]}/*.py",
    f"{ragas.__path__[0]}/../**/ragas*",
]:
    files = glob.glob(pattern, recursive=True)
    if files:
        print(f"\n{pattern}:")
        for f in files[:10]:  # 只显示前10个
            print(f"  {f}")
