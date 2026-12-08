"""
===============================================================================
全学科工程化教材编译器 - 自动化闭环判题桩 (Automated Test Harness)
关卡：第 2 关 - 超宽频真四电极生物阻抗模拟前端 (AD5940 篇)
===============================================================================
"""

import math
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def verify_afe_ad5940(f_min_hz, f_max_hz, rtia_ohm, ctia_pf, rcal_ohm, lp_filter_cf_uf):
    errors = []
    warnings = []

    # 1. 扫频频段覆盖校验
    if f_min_hz > 0.1:
        errors.append(f"[FAIL] 最小频率 {f_min_hz}Hz 未达标！生物组织低频细胞外极化效应需要覆盖到 <= 0.05Hz (AD5940 支持到 0.015Hz)")
    else:
        print(f"[PASS] 极低频覆盖断言合格: f_min = {f_min_hz} Hz")

    if f_max_hz < 100000:
        errors.append(f"[FAIL] 最大频率 {f_max_hz}Hz 过低！无法完整捕捉细胞膜电容穿透的 beta 频散区 (要求 >= 100kHz)")
    else:
        print(f"[PASS] 高频截止断言合格: f_max = {f_max_hz} Hz")

    # 2. 跨阻放大器 (TIA) 反馈网络断言
    if not (500 <= rtia_ohm <= 50000):
        errors.append(f"[FAIL] TIA 反馈电阻 Rtia={rtia_ohm} 欧姆超出创面生物阻抗最佳信噪比区间 (推荐 1k ~ 10k)")
    else:
        print(f"[PASS] TIA 反馈阻值合理性合格: Rtia = {rtia_ohm} Ohm")

    # TIA 极点频率
    if ctia_pf > 0:
        f_pole = 1.0 / (2 * math.pi * rtia_ohm * (ctia_pf * 1e-12))
        if f_pole < f_max_hz:
            errors.append(f"[FAIL] TIA 滤波极点频率 {f_pole/1000:.1f}kHz 低于最高工作频率 {f_max_hz/1000:.1f}kHz，会导致高频信号幅度严重衰减！")
        else:
            print(f"[PASS] TIA 闭环带宽与防自激电容校验合格: 极点频率 = {f_pole/1000:.1f} kHz")

    # 3. 0.1% 仪表级在线校准电阻断言
    if rcal_ohm not in [1000, 2000, 5000, 10000]:
        warnings.append(f"[WARN] 校准电阻 Rcal={rcal_ohm} 欧姆非标准高精档位，建议选用标准的 1.00k 或 10.0k 0.1% 薄膜电阻")
    else:
        print(f"[PASS] 标定基准电阻阻值断言合格: Rcal = {rcal_ohm} Ohm")

    # 总结
    print("-" * 50)
    if errors:
        print(f"[RESULT] 未通过 ({len(errors)} 项错误)")
        for err in errors:
            print("  " + err)
        return False
    else:
        print("[RESULT] 全部 PASS！AD5940 前端模拟参数完全符合高精度 EIS 测量标准！")
        if warnings:
            for w in warnings:
                print("  " + w)
        return True

if __name__ == "__main__":
    verify_afe_ad5940(
        f_min_hz=0.015,
        f_max_hz=200000,
        rtia_ohm=1000,
        ctia_pf=47,
        rcal_ohm=1000,
        lp_filter_cf_uf=0.1
    )
