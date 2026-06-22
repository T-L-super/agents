import psutil
import time
from datetime import datetime

print("=" * 70)
print("Python 进程监控")
print("=" * 70)
print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 70)

python_processes = []

for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info', 'create_time']):
    try:
        if proc.info['name'] == 'python.exe' or proc.info['name'] == 'python':
            # 获取命令行参数
            cmdline = proc.cmdline()
            working_dir = None

            try:
                working_dir = proc.cwd()
            except:
                pass

            # 获取CPU使用率
            cpu = proc.cpu_percent(interval=0.1)

            # 获取内存使用
            mem = proc.memory_info().rss / 1024 / 1024  # MB

            # 获取启动时间
            start_time = datetime.fromtimestamp(proc.info['create_time'])

            python_processes.append({
                'pid': proc.info['pid'],
                'cmdline': ' '.join(cmdline) if cmdline else '',
                'working_dir': working_dir,
                'cpu': cpu,
                'mem': mem,
                'start_time': start_time
            })

    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
        pass

print(f"\n找到 {len(python_processes)} 个Python进程:\n")

for i, proc in enumerate(sorted(python_processes, key=lambda x: x['start_time']), 1):
    print(f"{i}. PID: {proc['pid']}")
    print(f"   命令: {proc['cmdline'][:100]}...")
    if proc['working_dir']:
        print(f"   工作目录: {proc['working_dir']}")
    print(f"   CPU: {proc['cpu']:.1f}%")
    print(f"   内存: {proc['mem']:.1f} MB")
    print(f"   启动时间: {proc['start_time'].strftime('%H:%M:%S')}")
    print()

print("=" * 70)

# 检查是否有评估相关进程
eval_procs = [p for p in python_processes if 'run_eval' in p['cmdline'] or 'rag' in p['cmdline'].lower()]

if eval_procs:
    print(f"\n发现 {len(eval_procs)} 个可能的评估进程:")
    for proc in eval_procs:
        print(f"  - PID {proc['pid']}: {proc['cmdline'][:80]}")
else:
    print("\n未发现评估进程，可能评估已结束或未启动")

print("=" * 70)
