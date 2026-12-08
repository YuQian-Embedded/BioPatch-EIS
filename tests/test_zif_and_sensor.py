"""
===============================================================================
全学科工程化教材编译器 - 自动化闭环判题桩 (Automated Test Harness)
关卡：第 4 关 - 8-Pin ZIF 模块化分离接口与创面测温 (Sensor 篇)
===============================================================================
"""

import math
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def verify_zif_and_sensor(zif_pin_count, ntc_r25_kohm, ntc_b_val, r_pullup_kohm, adc_vref_v):
    errors = []
    warnings = []

    # 1. 接口引脚完整性校验
    if zif_pin_count != 8:
        errors.append(f"[FAIL] ZIF 引脚数={zif_pin_count} 不匹配！必须为 8-Pin 规划（四电极4线 + 选通2线 + 测温1线 + 屏蔽地1线）")
    else:
        print(f"[PASS] ZIF 接口针数校验合格: {zif_pin_count}-Pin 超薄下接式")

    # 2. NTC 测温分压与灵敏度断言
    if not (5.0 <= ntc_r25_kohm <= 20.0):
        warnings.append(f"[WARN] NTC 常温阻值 R25={ntc_r25_kohm}k 建议选择标准的 10k 阻值，与上拉分压电阻匹配")
    else:
        print(f"[PASS] NTC 标称阻值校验合格: R25 = {ntc_r25_kohm} kOhm")

    # 验证 37°C 人体核心创面温度下的分压中点电压
    t_wound_k = 37.0 + 273.15
    t25_k = 25.0 + 273.15
    r_wound = ntc_r25_kohm * math.exp(ntc_b_val * (1.0/t_wound_k - 1.0/t25_k))
    v_out_wound = adc_vref_v * (r_wound / (r_wound + r_pullup_kohm))
    
    ratio = v_out_wound / adc_vref_v
    if not (0.25 <= ratio <= 0.75):
        errors.append(f"[FAIL] 创面温度下分压电压处于两极区间 (Vout/Vref={ratio:.2f})，导致 ADC 量化阶跃误差过大！建议调整上拉电阻阻值")
    else:
        print(f"[PASS] 创面特征温区 (37°C) ADC 量化动态范围最佳: Vout/Vref = {ratio*100:.1f}%")

    # 总结
    print("-" * 50)
    if errors:
        print(f"[RESULT] 未通过 ({len(errors)} 项错误)")
        for err in errors:
            print("  " + err)
        return False
    else:
        print("[RESULT] 全部 PASS！ZIF 接口与 NTC 测温前端电气规范全部通过验证！")
        if warnings:
            for w in warnings:
                print("  " + w)
        return True

if __name__ == "__main__":
    verify_zif_and_sensor(
        zif_pin_count=8,
        ntc_r25_kohm=10.0,
        ntc_b_val=3950,
        r_pullup_kohm=10.0,
        adc_vref_v=3.0
    )
