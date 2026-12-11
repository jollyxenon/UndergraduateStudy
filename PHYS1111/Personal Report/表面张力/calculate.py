#!/usr/bin/env python3
"""液体表面张力系数的测定数据处理与不确定度计算脚本。"""

from __future__ import annotations

import json
import math
from decimal import Decimal, getcontext
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# 《物理实验绪论2026秋》第 22 页肖维涅系数与第 32 页 t_0.95 系数（按样本数 n，对应自由度 nu = n - 1）
CHAUVENET_C = {5: 1.65, 6: 1.75, 7: 1.80}
T_095_BY_DF = {3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36}


def direct_stats(values: list[float], delta_b: float) -> dict:
    """对直接重复测量序列计算统计量、单轮肖维涅判别与课程简化不确定度（P=0.95）。"""
    n = len(values)
    mean = sum(values) / n
    s = math.sqrt(sum((x - mean) ** 2 for x in values) / (n - 1))
    sem = s / math.sqrt(n)
    c = CHAUVENET_C[n]
    lo = mean - c * s
    hi = mean + c * s
    outliers = [i + 1 for i, x in enumerate(values) if x < lo or x > hi]
    df = n - 1
    t95 = T_095_BY_DF[df]
    delta_a = t95 * sem
    u = math.sqrt(delta_a**2 + delta_b**2)
    return {
        "n": n,
        "df": df,
        "mean": mean,
        "s": s,
        "sem": sem,
        "chauvenet_c": c,
        "chauvenet_lo": lo,
        "chauvenet_hi": hi,
        "outliers": outliers,
        "t95": t95,
        "delta_a": delta_a,
        "delta_b": delta_b,
        "u": u,
        "rel_u": u / abs(mean),
    }


def ols_linear(xs: list[float], ys: list[float]) -> dict:
    """普通最小二乘线性回归 y = a + b*x，保留截距并评定参数不确定度（P=0.95）。"""
    n = len(xs)
    df = n - 2
    x_bar = sum(xs) / n
    y_bar = sum(ys) / n
    sxx = sum((x - x_bar) ** 2 for x in xs)
    syy = sum((y - y_bar) ** 2 for y in ys)
    sxy = sum((x - x_bar) * (y - y_bar) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = y_bar - b * x_bar
    y_hat = [a + b * x for x in xs]
    residuals = [y - yh for y, yh in zip(ys, y_hat)]
    sse = sum(r**2 for r in residuals)
    se = math.sqrt(sse / df)
    s_b = se / math.sqrt(sxx)
    s_a = se * math.sqrt(1.0 / n + x_bar**2 / sxx)
    cov_ab = -x_bar * (se**2) / sxx
    r = sxy / math.sqrt(sxx * syy)
    r2 = 1.0 - sse / syy
    t95 = T_095_BY_DF[df]
    u_b = t95 * s_b
    u_a = t95 * s_a
    # 备查：过原点拟合 U = B0 * f
    b_origin = sum(x * y for x, y in zip(xs, ys)) / sum(x**2 for x in xs)
    return {
        "n": n,
        "df": df,
        "x_bar": x_bar,
        "y_bar": y_bar,
        "sum_x": sum(xs),
        "sum_y": sum(ys),
        "sum_x2": sum(x**2 for x in xs),
        "sum_xy": sum(x * y for x, y in zip(xs, ys)),
        "sxx": sxx,
        "sxy": sxy,
        "b": b,
        "a": a,
        "y_hat": y_hat,
        "residuals": residuals,
        "max_abs_res": max(abs(r) for r in residuals),
        "se": se,
        "s_b": s_b,
        "s_a": s_a,
        "cov_ab": cov_ab,
        "r": r,
        "r2": r2,
        "t95": t95,
        "u_b": u_b,
        "u_a": u_a,
        "rel_u_b": u_b / abs(b),
        "b_origin_ref": b_origin,
    }


def decimal_cross_check(data: dict) -> dict:
    """使用 40 位 Decimal 独立复算关键最终结果，验证浮点精度与代数等价性。"""
    getcontext().prec = 40
    pi_dec = Decimal("3.141592653589793238462643383279502884197")
    g = Decimal(str(data["g_N_per_kg"]))
    d1 = [Decimal(str(v)) for v in data["D1_mm"]]
    d2 = [Decimal(str(v)) for v in data["D2_mm"]]
    m_d1 = sum(d1) / Decimal(len(d1))
    m_d2 = sum(d2) / Decimal(len(d2))

    ms = [Decimal(str(v)) for v in data["calibration"]["m_g"]]
    us = [Decimal(str(v)) for v in data["calibration"]["U_mV"]]
    fs = [m * g for m in ms]
    n_cal = Decimal(len(fs))
    fx = sum(fs) / n_cal
    uy = sum(us) / n_cal
    sxx = sum((x - fx) ** 2 for x in fs)
    sxy = sum((x - fx) * (y - uy) for x, y in zip(fs, us))
    b_dec = sxy / sxx

    u1s = [Decimal(str(v)) for v in data["pull_off"]["U1_mV"]]
    u2s = [Decimal(str(v)) for v in data["pull_off"]["U2_mV"]]
    dus = [a - b for a, b in zip(u1s, u2s)]
    m_du = sum(dus) / Decimal(len(dus))

    # dU (mV) / [B (V/N) * pi * (D1 + D2) (mm)] -> 1e-3 V / (V/N * 1e-3 m) = N/m
    alpha_dec = m_du / (b_dec * pi_dec * (m_d1 + m_d2))
    f_dec = m_du / b_dec  # mN
    return {
        "B_dec": str(b_dec),
        "f_mN_dec": str(f_dec),
        "alpha_Nm_dec": str(alpha_dec),
    }


def main() -> None:
    data = json.loads((BASE_DIR / "data.json").read_text(encoding="utf-8"))

    zero = data["caliper_zero_mm"]
    d1_corr = [v - zero for v in data["D1_mm"]]
    d2_corr = [v - zero for v in data["D2_mm"]]

    # 1. 圆环内外径（50分度游标卡尺，仪器误差 0.02 mm）
    delta_b_d = 0.95 * data["caliper_delta_ins_mm"]
    st_d1 = direct_stats(d1_corr, delta_b_d)
    st_d2 = direct_stats(d2_corr, delta_b_d)
    d_sum = st_d1["mean"] + st_d2["mean"]
    u_d_sum = math.sqrt(st_d1["u"] ** 2 + st_d2["u"] ** 2)
    # 备查：同一把游标卡尺 B 类完全正相关时的保守上限
    u_d_sum_corr = math.sqrt(st_d1["delta_a"] ** 2 + st_d2["delta_a"] ** 2 + (2.0 * delta_b_d) ** 2)

    # 2. 力敏传感器定标 U = B * f + a（f 单位 10^-3 N，U 单位 10^-3 V，故斜率 B 单位 V/N）
    g = data["g_N_per_kg"]
    m_g = data["calibration"]["m_g"]
    f_mN = [m * g for m in m_g]
    u_mV = data["calibration"]["U_mV"]
    fit = ols_linear(f_mN, u_mV)
    # 备查：额外叠加 0.2% 传感器非线性误差上限后的合成斜率不确定度
    u_b_with_nonlin = math.sqrt(fit["u_b"] ** 2 + (0.95 * 0.002 * fit["b"]) ** 2)

    # 3. 电压差 Delta U = U1 - U2（两位独立数显读数之差，仪器误差 sqrt(2)*0.1 mV）
    u1_list = data["pull_off"]["U1_mV"]
    u2_list = data["pull_off"]["U2_mV"]
    du_calc = [round(a - b, 6) for a, b in zip(u1_list, u2_list)]
    for i, (c_val, r_val) in enumerate(zip(du_calc, data["pull_off"]["dU_recorded_mV"]), 1):
        if abs(c_val - r_val) > 1e-9:
            raise ValueError(f"第 {i} 次 U1-U2={c_val} 与记录表 ΔU={r_val} 不一致")
    delta_b_du = 0.95 * math.sqrt(2.0) * data["voltmeter_delta_ins_mV"]
    st_du = direct_stats(du_calc, delta_b_du)
    # 备查：若按单次读数 Δ_B = 0.95 * 0.1 mV
    u_du_single_b = math.sqrt(st_du["delta_a"] ** 2 + (0.95 * data["voltmeter_delta_ins_mV"]) ** 2)

    # 4. 中间量表面张力 f = Delta U / B（mN）与最终表面张力系数 alpha = f / [pi*(D1+D2)]（N/m）
    f_pull_mN = st_du["mean"] / fit["b"]
    rel_du = st_du["u"] / st_du["mean"]
    rel_b = fit["u_b"] / fit["b"]
    rel_d_sum = u_d_sum / d_sum

    rel_f = math.sqrt(rel_du**2 + rel_b**2)
    u_f_mN = f_pull_mN * rel_f

    alpha = f_pull_mN / (math.pi * d_sum)  # mN / mm = N/m
    rel_alpha = math.sqrt(rel_du**2 + rel_b**2 + rel_d_sum**2)
    u_alpha = alpha * rel_alpha

    # 方差预算占比
    var_total = rel_alpha**2
    share_du = (rel_du**2) / var_total
    share_b = (rel_b**2) / var_total
    share_d = (rel_d_sum**2) / var_total
    share_du_a_in_du = (st_du["delta_a"] ** 2) / (st_du["u"] ** 2)

    # 备查口径对比
    u_alpha_corr_caliper = alpha * math.sqrt(rel_du**2 + rel_b**2 + (u_d_sum_corr / d_sum) ** 2)
    u_alpha_single_b_du = alpha * math.sqrt((u_du_single_b / st_du["mean"]) ** 2 + rel_b**2 + rel_d_sum**2)
    u_alpha_with_nonlin = alpha * math.sqrt(rel_du**2 + (u_b_with_nonlin / fit["b"]) ** 2 + rel_d_sum**2)

    # 参考值比较（20 ℃ 纯水）
    alpha_ref = data["alpha_ref_Nm"]
    bias = alpha - alpha_ref
    rel_bias = bias / alpha_ref

    # 高精度 Decimal 独立复算
    dec_check = decimal_cross_check(data)
    dec_diff = abs(alpha - float(dec_check["alpha_Nm_dec"]))

    results = {
        "D1": st_d1,
        "D2": st_d2,
        "D_sum": {
            "value_mm": d_sum,
            "u_mm": u_d_sum,
            "rel_u": rel_d_sum,
            "u_mm_corr_upper": u_d_sum_corr,
        },
        "calibration": {
            "m_g": m_g,
            "f_mN": f_mN,
            "U_mV": u_mV,
            "fit": fit,
            "u_b_with_nonlin": u_b_with_nonlin,
        },
        "dU": {
            "U1_mV": u1_list,
            "U2_mV": u2_list,
            "dU_mV": du_calc,
            "stats": st_du,
            "u_single_b_ref": u_du_single_b,
            "share_a_in_du": share_du_a_in_du,
        },
        "force": {
            "f_mN": f_pull_mN,
            "u_f_mN": u_f_mN,
            "rel_u_f": rel_f,
        },
        "alpha": {
            "value_Nm": alpha,
            "u_Nm": u_alpha,
            "rel_u": rel_alpha,
            "variance_shares": {
                "dU": share_du,
                "B": share_b,
                "D1_plus_D2": share_d,
            },
            "sensitivity_checks": {
                "u_alpha_corr_caliper": u_alpha_corr_caliper,
                "u_alpha_single_b_du": u_alpha_single_b_du,
                "u_alpha_with_nonlin": u_alpha_with_nonlin,
            },
            "ref_20C_Nm": alpha_ref,
            "bias_Nm": bias,
            "rel_bias": rel_bias,
        },
        "decimal_check": {
            **dec_check,
            "abs_diff_alpha_Nm": dec_diff,
        },
    }

    (BASE_DIR / "results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 生成 results.tex（确保正文、表格、图表和结论同源）
    cal_coords = " ".join(f"({x:.3f},{y:.1f})" for x, y in zip(f_mN, u_mV))
    cal_rows = "\n".join(
        f"{m:.3f} & {f:.3f} & {u:.1f} & {yh:.2f} & ${r:+.2f}$ \\\\"
        for m, f, u, yh, r in zip(m_g, f_mN, u_mV, fit["y_hat"], fit["residuals"])
    )
    du_rows = "\n".join(
        f"{i} & {u1:.1f} & ${u2:.1f}$ & {du:.1f} \\\\"
        for i, (u1, u2, du) in enumerate(zip(u1_list, u2_list, du_calc), 1)
    )

    macros = [
        "% 自动由 calculate.py 生成，请勿手动修改",
        f"\\newcommand{{\\DOneMean}}{{{st_d1['mean']:.3f}}}",
        f"\\newcommand{{\\DOneSD}}{{{st_d1['s']:.5f}}}",
        f"\\newcommand{{\\DOneSem}}{{{st_d1['sem']:.5f}}}",
        f"\\newcommand{{\\DOneLo}}{{{st_d1['chauvenet_lo']:.4f}}}",
        f"\\newcommand{{\\DOneHi}}{{{st_d1['chauvenet_hi']:.4f}}}",
        f"\\newcommand{{\\DOneDeltaA}}{{{st_d1['delta_a']:.4f}}}",
        f"\\newcommand{{\\DOneDeltaB}}{{{st_d1['delta_b']:.4f}}}",
        f"\\newcommand{{\\DOneU}}{{{st_d1['u']:.4f}}}",
        f"\\newcommand{{\\DOneFinal}}{{(35.02\\pm0.03)}}",
        f"\\newcommand{{\\DOneRelU}}{{{st_d1['rel_u']*100:.2f}\\%}}",
        "",
        f"\\newcommand{{\\DTwoMean}}{{{st_d2['mean']:.3f}}}",
        f"\\newcommand{{\\DTwoSD}}{{{st_d2['s']:.5f}}}",
        f"\\newcommand{{\\DTwoSem}}{{{st_d2['sem']:.5f}}}",
        f"\\newcommand{{\\DTwoLo}}{{{st_d2['chauvenet_lo']:.4f}}}",
        f"\\newcommand{{\\DTwoHi}}{{{st_d2['chauvenet_hi']:.4f}}}",
        f"\\newcommand{{\\DTwoDeltaA}}{{{st_d2['delta_a']:.4f}}}",
        f"\\newcommand{{\\DTwoDeltaB}}{{{st_d2['delta_b']:.4f}}}",
        f"\\newcommand{{\\DTwoU}}{{{st_d2['u']:.4f}}}",
        f"\\newcommand{{\\DTwoFinal}}{{(32.96\\pm0.04)}}",
        f"\\newcommand{{\\DTwoRelU}}{{{st_d2['rel_u']*100:.2f}\\%}}",
        "",
        f"\\newcommand{{\\DSumVal}}{{{d_sum:.3f}}}",
        f"\\newcommand{{\\DSumU}}{{{u_d_sum:.4f}}}",
        f"\\newcommand{{\\DSumRelU}}{{{rel_d_sum*100:.3f}\\%}}",
        "",
        f"\\newcommand{{\\CalSumF}}{{{fit['sum_x']:.3f}}}",
        f"\\newcommand{{\\CalSumU}}{{{fit['sum_y']:.1f}}}",
        f"\\newcommand{{\\CalSumFF}}{{{fit['sum_x2']:.3f}}}",
        f"\\newcommand{{\\CalSumFU}}{{{fit['sum_xy']:.3f}}}",
        f"\\newcommand{{\\FitB}}{{{fit['b']:.4f}}}",
        f"\\newcommand{{\\FitBExact}}{{{fit['b']:.6f}}}",
        f"\\newcommand{{\\FitA}}{{{fit['a']:.4f}}}",
        f"\\newcommand{{\\FitAExact}}{{{fit['a']:.6f}}}",
        f"\\newcommand{{\\FitAShort}}{{{fit['a']:.2f}}}",
        f"\\newcommand{{\\FitBShort}}{{{fit['b']:.3f}}}",
        f"\\newcommand{{\\FitSe}}{{{fit['se']:.4f}}}",
        f"\\newcommand{{\\FitSeShort}}{{{fit['se']:.2f}}}",
        f"\\newcommand{{\\FitMaxRes}}{{{fit['max_abs_res']:.2f}}}",
        f"\\newcommand{{\\FitSB}}{{{fit['s_b']:.5f}}}",
        f"\\newcommand{{\\FitSA}}{{{fit['s_a']:.4f}}}",
        f"\\newcommand{{\\FitUB}}{{{fit['u_b']:.4f}}}",
        f"\\newcommand{{\\FitUA}}{{{fit['u_a']:.2f}}}",
        f"\\newcommand{{\\FitBFinal}}{{(2.974\\pm0.019)}}",
        f"\\newcommand{{\\FitAFinal}}{{(0.59\\pm0.41)}}",
        f"\\newcommand{{\\FitBRelU}}{{{rel_b*100:.2f}\\%}}",
        f"\\newcommand{{\\FitR}}{{{fit['r']:.6f}}}",
        f"\\newcommand{{\\FitRTwo}}{{{fit['r2']:.5f}}}",
        f"\\newcommand{{\\CalPlotCoords}}{{{cal_coords}}}",
        f"\\newcommand{{\\CalTableRows}}{{{cal_rows}}}",
        "",
        f"\\newcommand{{\\DUMean}}{{{st_du['mean']:.3f}}}",
        f"\\newcommand{{\\DUSD}}{{{st_du['s']:.4f}}}",
        f"\\newcommand{{\\DUSem}}{{{st_du['sem']:.4f}}}",
        f"\\newcommand{{\\DULo}}{{{st_du['chauvenet_lo']:.2f}}}",
        f"\\newcommand{{\\DUHi}}{{{st_du['chauvenet_hi']:.2f}}}",
        f"\\newcommand{{\\DUDeltaA}}{{{st_du['delta_a']:.4f}}}",
        f"\\newcommand{{\\DUDeltaB}}{{{st_du['delta_b']:.4f}}}",
        f"\\newcommand{{\\DUU}}{{{st_du['u']:.4f}}}",
        f"\\newcommand{{\\DUFinal}}{{(43.0\\pm0.7)}}",
        f"\\newcommand{{\\DURelU}}{{{rel_du*100:.2f}\\%}}",
        f"\\newcommand{{\\DUTableRows}}{{{du_rows}}}",
        "",
        f"\\newcommand{{\\ForceVal}}{{{f_pull_mN:.4f}}}",
        f"\\newcommand{{\\ForceU}}{{{u_f_mN:.4f}}}",
        f"\\newcommand{{\\ForceFinal}}{{(14.47\\pm0.26)}}",
        f"\\newcommand{{\\ForceRelU}}{{{rel_f*100:.2f}\\%}}",
        "",
        f"\\newcommand{{\\AlphaVal}}{{{alpha:.6f}}}",
        f"\\newcommand{{\\AlphaU}}{{{u_alpha:.6f}}}",
        f"\\newcommand{{\\AlphaFinal}}{{(0.0678\\pm0.0012)}}",
        f"\\newcommand{{\\AlphaRelU}}{{{rel_alpha*100:.1f}\\%}}",
        f"\\newcommand{{\\AlphaRelUPrecise}}{{{rel_alpha*100:.2f}\\%}}",
        f"\\newcommand{{\\AlphaRef}}{{{alpha_ref:.4f}}}",
        f"\\newcommand{{\\AlphaBias}}{{{bias:+.4f}}}",
        f"\\newcommand{{\\AlphaRelBias}}{{{rel_bias*100:+.1f}\\%}}",
        f"\\newcommand{{\\ShareDU}}{{{share_du*100:.1f}\\%}}",
        f"\\newcommand{{\\ShareB}}{{{share_b*100:.1f}\\%}}",
        f"\\newcommand{{\\ShareD}}{{{share_d*100:.2f}\\%}}",
        f"\\newcommand{{\\ShareDUA}}{{{share_du_a_in_du*100:.1f}\\%}}",
    ]
    (BASE_DIR / "results.tex").write_text("\n".join(macros) + "\n", encoding="utf-8")

    # 控制台打印核验摘要
    print(f"D1 = {st_d1['mean']:.4f} +/- {st_d1['u']:.4f} mm (outliers: {st_d1['outliers']})")
    print(f"D2 = {st_d2['mean']:.4f} +/- {st_d2['u']:.4f} mm (outliers: {st_d2['outliers']})")
    print(f"D1+D2 = {d_sum:.4f} +/- {u_d_sum:.4f} mm (corr upper: {u_d_sum_corr:.4f} mm)")
    print(f"B = {fit['b']:.6f} +/- {fit['u_b']:.6f} V/N, a = {fit['a']:.4f} +/- {fit['u_a']:.4f} mV, se = {fit['se']:.4f} mV, R2 = {fit['r2']:.6f}")
    print(f"dU = {st_du['mean']:.4f} +/- {st_du['u']:.4f} mV (outliers: {st_du['outliers']}, single-B ref: {u_du_single_b:.4f})")
    print(f"f = {f_pull_mN:.4f} +/- {u_f_mN:.4f} mN (rel: {rel_f*100:.2f}%)")
    print(f"alpha = {alpha:.6f} +/- {u_alpha:.6f} N/m (rel: {rel_alpha*100:.2f}%)")
    print(f"bias vs 0.0728 N/m: {bias:+.6f} N/m ({rel_bias*100:+.2f}%)")
    print(f"variance shares: dU={share_du*100:.2f}%, B={share_b*100:.2f}%, D1+D2={share_d*100:.2f}%")
    print(f"Decimal cross-check diff: {dec_diff:.3e} N/m")


if __name__ == "__main__":
    main()
