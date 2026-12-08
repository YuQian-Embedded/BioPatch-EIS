"""
===============================================================================
全学科工程化教材编译器 - 全系统综合闭环自动化终审脚本
===============================================================================
一键运行全系统 4 大子模块判题桩：
python tests/run_all_tests.py
"""

import sys
import subprocess

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

tests = [
    ("模块一: 超微功耗电源管理 (nPM1100)", "tests/test_power_module.py"),
    ("模块二: 四电极阻抗模拟前端 (AD5940)", "tests/test_afe_ad5940.py"),
    ("模块三: 核心主控与射频系统 (nRF52840)", "tests/test_mcu_nrf52840.py"),
    ("模块四: ZIF 接口与创面微温差 (Sensors)", "tests/test_zif_and_sensor.py"),
]

all_passed = True
print("="*65)
print(">>> [START] 创面智能监测贴片硬件重构 全系统自动化闭环终审")
print("="*65 + "\n")

for name, script in tests:
    print(f"\n--- 正在验证 [{name}] ---")
    res = subprocess.run([sys.executable, script], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print(res.stdout)
    if res.returncode != 0 or "[FAIL]" in res.stdout:
        all_passed = False

print("="*65)
if all_passed:
    print("[SUCCESS] 恭喜！全系统 4 大核心模块理论计算与工程约束全部 PASS！")
    print("硬件设计已达到可以直接在嘉立创 EDA 专业版中投板 FPC 的工业级标准！")
else:
    print("[WARNING] 警告：部分模块测试未通过，请检查对应参数并重新运行。")
print("="*65)
