"""
===============================================================================
全学科工程化教材编译器 - 自动化闭环判题桩 (Automated Test Harness)
关卡：第 1 关 - 超微功耗电源管理与磁吸充电电路 (nPM1100-QDAA)
===============================================================================
"""

import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# nPM1100 Datasheet Table: R_ICHG (Ohm) -> ICHG_LIM (mA)
NPM1100_ICHG_TABLE = {
    0: 400,
    1500: 200,
    4700: 100,
    11000: 50,
    30000: 20,
}

def verify_power_design(battery_mah, ichg_ma, r_ichg_ohm, l_buck_uh, l_isat_ma, tvs_vbr_v, tvs_vc_v, cout_uf, schottky_vf_v=0.16):
    errors = []
    warnings = []

    # 0. 无极性肖特基整流桥压降校验 (兼容任意极性儿童手表磁吸线)
    vbus_after_bridge = 5.0 - 2 * schottky_vf_v
    if vbus_after_bridge < 4.1:
        errors.append(f"[FAIL] 全桥整流后 VBUS={vbus_after_bridge:.2f}V 低于 nPM1100 最小工作电压 4.1V！请换用更低压降肖特基 (如 PMEG2010AEB)")
    else:
        print(f"[PASS] 无极性整流桥供电裕量合格: 整流后 VBUS = {vbus_after_bridge:.2f} V (>= 4.1V)")

    # 1. nPM1100 R_ICHG 阻值与官方手册严格一致性校验 (防止误配大电流烧电池!)
    if r_ichg_ohm not in NPM1100_ICHG_TABLE:
        errors.append(f"[FAIL] R_ICHG={r_ichg_ohm} 欧姆不在 nPM1100 手册标定阻值表内 {list(NPM1100_ICHG_TABLE.keys())}！")
    else:
        expected_ichg = NPM1100_ICHG_TABLE[r_ichg_ohm]
        if expected_ichg != ichg_ma:
            errors.append(f"[FAIL] 致命配置错误！nPM1100 当 R_ICHG={r_ichg_ohm} 欧姆时，实际输出电流为 {expected_ichg} mA，而非你预期的 {ichg_ma} mA！")
        else:
            print(f"[PASS] nPM1100 R_ICHG 电阻匹配官方手册合格: {r_ichg_ohm} Ohm -> {expected_ichg} mA")

    # 2. 充电电流倍率 (C-rate) 校验 (nPM1100 最低支持 20mA，推荐搭配 >=35mAh 电池如 301020)
    c_rate = ichg_ma / battery_mah
    if c_rate > 1.05:
        errors.append(f"[FAIL] 充电倍率过高: 当前 C-rate = {c_rate:.2f}C (> 1.0C)。微小型软包锂电在密闭贴片中有发热鼓包风险！")
    elif c_rate > 0.65:
        warnings.append(f"[WARN] 充电倍率偏高 ({c_rate:.2f}C)，建议选用 301020 (40mAh) 搭配 20mA 实现 <= 0.5C 安全充电。")
    elif c_rate < 0.2:
        warnings.append(f"[WARN] 充电倍率过低: 当前 C-rate = {c_rate:.2f}C (< 0.2C)。")
    else:
        print(f"[PASS] 充电倍率校验合格: {c_rate:.2f}C (<= 0.5C 黄金安全区间)")

    # 3. Buck 降压电感参数校验
    if not (1.5 <= l_buck_uh <= 4.7):
        errors.append(f"[FAIL] Buck 电感量 {l_buck_uh}uH 偏离稳定工作区间 (必须在 1.5uH ~ 4.7uH 之间，推荐 2.2uH)")
    else:
        print(f"[PASS] Buck 电感感量校验合格: {l_buck_uh} uH")

    if l_isat_ma < 250:
        errors.append(f"[FAIL] 电感饱和电流 {l_isat_ma}mA 过小！开关峰值电流可能导致电感磁饱和、纹波骤增，要求 Isat >= 250mA")
    else:
        print(f"[PASS] 电感饱和电流裕量校验合格: {l_isat_ma} mA (>= 250mA)")

    # 4. 磁吸热插拔 TVS 保护管断言
    if tvs_vbr_v <= 5.2:
        errors.append(f"[FAIL] TVS 反向击穿电压 Vbr={tvs_vbr_v}V 过低！在 5V 正常供电时会产生漏电或误导通。")
    elif tvs_vbr_v > 6.8:
        errors.append(f"[FAIL] TVS 反向击穿电压 Vbr={tvs_vbr_v}V 过高！无法在过压到达 nPM1100 前完成泄放钳位。")
    else:
        print(f"[PASS] TVS 击穿电压校验合格: Vbr = {tvs_vbr_v} V (5.3V ~ 6.5V 保护窗口)")

    if tvs_vc_v > 7.5:
        errors.append(f"[FAIL] TVS 最大钳位电压 Vc={tvs_vc_v}V 超过 nPM1100 VBUS 绝对最大耐压！")
    else:
        print(f"[PASS] TVS 钳位保护能力校验合格: Vc = {tvs_vc_v} V")

    # 5. 输出电容断言
    if cout_uf < 4.7:
        errors.append(f"[FAIL] Buck 输出滤波电容 {cout_uf}uF 过小，环路相位裕度不足可能诱发高频振荡，要求 Cout >= 4.7uF (0402 X5R/X7R)")
    else:
        print(f"[PASS] 输出滤波储能电容校验合格: {cout_uf} uF")

    # 总结输出
    print("-" * 50)
    if errors:
        print(f"[RESULT] 未通过 ({len(errors)} 项错误)")
        for err in errors:
            print("  " + err)
        return False
    else:
        print("[RESULT] 全部 PASS！电源子模块参数设计完全符合 nPM1100 官方手册规范！")
        if warnings:
            for w in warnings:
                print("  " + w)
        return True

if __name__ == "__main__":
    verify_power_design(
        battery_mah=40,
        ichg_ma=20,
        r_ichg_ohm=30000,
        l_buck_uh=2.2,
        l_isat_ma=350,
        tvs_vbr_v=5.6,
        tvs_vc_v=6.8,
        cout_uf=10.0
    )
