"""
===============================================================================
全学科工程化教材编译器 - 自动化闭环判题桩 (Automated Test Harness)
关卡：第 3 关 - 核心主控与 2.4GHz 射频系统 (nRF52840 篇)
===============================================================================
"""

import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def verify_mcu_nrf52840(c_load_32m_pf, c_ext_32m_pf, c_load_32k_pf, c_ext_32k_pf, l_dcdc1_nh, l_dcdc2_uh):
    errors = []
    warnings = []

    # 1. 32MHz 高速晶振外接匹配电容断言: C_ext = 2 * (C_load - C_pin)
    c_pin = 3.5
    expected_c_ext_32m = 2 * (c_load_32m_pf - c_pin)
    if abs(c_ext_32m_pf - expected_c_ext_32m) > 3.0:
        errors.append(f"[FAIL] 32MHz 匹配电容 {c_ext_32m_pf}pF 与标称负载容值 {c_load_32m_pf}pF 失配！计算应为 ~{expected_c_ext_32m:.1f}pF (典型 8~12pF)")
    else:
        print(f"[PASS] 32MHz 晶振负载匹配电容校验合格: C_ext = {c_ext_32m_pf} pF")

    # 2. 32.768kHz 低速 RTC 晶振匹配断言
    expected_c_ext_32k = 2 * (c_load_32k_pf - c_pin)
    if abs(c_ext_32k_pf - expected_c_ext_32k) > 4.0:
        errors.append(f"[FAIL] 32.768kHz 匹配电容 {c_ext_32k_pf}pF 失配！可能导致 RTC 停振或频偏引发蓝牙断连，应为 ~{expected_c_ext_32k:.1f}pF")
    else:
        print(f"[PASS] 32.768kHz 晶振负载电容校验合格: C_ext = {c_ext_32k_pf} pF")

    # 3. 片上 DC-DC 降压开关 LC 滤波断言 (DCC 引脚高效率供电)
    if not (10 <= l_dcdc1_nh <= 20):
        errors.append(f"[FAIL] 片内 DC-DC 高频谐振电感 L_dcdc1={l_dcdc1_nh}nH 偏离 Nordic 官方指定规格 (15nH 0402 高频叠层电感)")
    else:
        print(f"[PASS] 片内 DC-DC 高频匹配电感校验合格: L1 = {l_dcdc1_nh} nH")

    if not (8.0 <= l_dcdc2_uh <= 12.0):
        errors.append(f"[FAIL] 片内 DC-DC 储能功率电感 L_dcdc2={l_dcdc2_uh}uH 偏离官方推荐规格 (10uH 0402/0603)")
    else:
        print(f"[PASS] 片内 DC-DC 储能电感校验合格: L2 = {l_dcdc2_uh} uH")

    # 总结
    print("-" * 50)
    if errors:
        print(f"[RESULT] 未通过 ({len(errors)} 项错误)")
        for err in errors:
            print("  " + err)
        return False
    else:
        print("[RESULT] 全部 PASS！nRF52840 射频与核心供电拓扑符合 Nordic 官方规格！")
        if warnings:
            for w in warnings:
                print("  " + w)
        return True

if __name__ == "__main__":
    verify_mcu_nrf52840(
        c_load_32m_pf=8.0,
        c_ext_32m_pf=10.0,
        c_load_32k_pf=9.0,
        c_ext_32k_pf=12.0,
        l_dcdc1_nh=15,
        l_dcdc2_uh=10.0
    )
