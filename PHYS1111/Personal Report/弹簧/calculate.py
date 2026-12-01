"""基于弹簧谐振子实测数据计算静态伸长法与动态周期法的劲度系数及不确定度，输出 results.json 与 results.tex。"""
from decimal import Decimal, getcontext
import json
import math
import statistics
from pathlib import Path

getcontext().prec = 50

root = Path(__file__).resolve().parent
data = json.loads((root / "data.json").read_text(encoding="utf-8"))

prob = data["constants"]["probability"]                  # 0.95
g_val = data["constants"]["g_N_per_kg"]                  # 9.794 N/kg
p_num, p_den = data["constants"]["spring_effective_mass_factor_P"]
P_factor = p_num / p_den                                 # 1/3

err_vernier_mm = data["instruments"]["jolly_vernier_error_mm"]  # 0.02 mm
err_balance_g = data["instruments"]["balance_error_g"]          # 0.01 g
err_timer_s = data["instruments"]["hall_timer_error_s"]         # 0.001 s

t_by_df = data["course_t_factors_0p95_by_df"]
chauvenet = data["chauvenet_factors"]

tex_lines = []


def macro(name, value):
    """注册一条 LaTeX 数值/文本宏。"""
    tex_lines.append("\\newcommand{\\" + name + "}{" + str(value) + "}")


def ols_fit(xs, ys):
    """普通最小二乘线性回归 y = k * x + a。"""
    m = len(xs)
    df = m - 2
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    syy = sum((y - my) ** 2 for y in ys)
    k = sxy / sxx
    a = my - k * mx
    residuals = [y - (k * x + a) for x, y in zip(xs, ys)]
    sse = sum(r ** 2 for r in residuals)
    se = math.sqrt(sse / df)
    sk = se / math.sqrt(sxx)
    sa = se * math.sqrt(1.0 / m + (mx ** 2) / sxx)
    r2 = (sxy ** 2) / (sxx * syy)
    r = math.copysign(math.sqrt(r2), sxy)
    t_df = t_by_df[str(df)]
    return {
        "m": m,
        "df": df,
        "mean_x": mx,
        "mean_y": my,
        "sxx": sxx,
        "sxy": sxy,
        "syy": syy,
        "k": k,
        "a": a,
        "se": se,
        "sk": sk,
        "sa": sa,
        "r2": r2,
        "r": r,
        "t_factor": t_df,
        "U_k": t_df * sk,
        "U_a": t_df * sa,
        "residuals": residuals,
    }


# ==================== 第一部分：新型焦利秤静态伸长法 ====================
loading = data["part1_static_jolly"]["loading"]
unloading_rec = data["part1_static_jolly"]["unloading_recorded_order"]
unloading_by_m = sorted(unloading_rec, key=lambda item: item["m_g"])

y0_inc_mm = loading[0]["y_mm"]           # m = 0 初始长度 275.30 mm
y0_dec_mm = unloading_by_m[0]["y_mm"]    # m = 0 卸载终态长度 275.70 mm

m_inc_g = [item["m_g"] for item in loading]
y_inc_mm = [item["y_mm"] for item in loading]
dy_inc_mm = [y - y0_inc_mm for y in y_inc_mm]
F_inc_mN = [m * g_val for m in m_inc_g]

# 减砝码表按实验记录顺序（m = 9 -> 0）展示，回归按点集计算（与顺序无关）
m_dec_rec_g = [item["m_g"] for item in unloading_rec]
y_dec_rec_mm = [item["y_mm"] for item in unloading_rec]
dy_dec_rec_mm = [y - y0_dec_mm for y in y_dec_rec_mm]
F_dec_rec_mN = [m * g_val for m in m_dec_rec_g]

m_dec_g = [item["m_g"] for item in unloading_by_m]
y_dec_mm = [item["y_mm"] for item in unloading_by_m]
dy_dec_mm = [y - y0_dec_mm for y in y_dec_mm]
F_dec_mN = [m * g_val for m in m_dec_g]

# 单位统一换算为 SI（m 与 N）做回归，斜率直接为 N/m；同时截距换算为 10^-3 N 便于对照图表
reg_inc = ols_fit([v * 1e-3 for v in dy_inc_mm], [f * 1e-3 for f in F_inc_mN])
reg_dec = ols_fit([v * 1e-3 for v in dy_dec_mm], [f * 1e-3 for f in F_dec_mN])

K_inc = reg_inc["k"]
U_K_inc = reg_inc["U_k"]
K_dec = reg_dec["k"]
U_K_dec = reg_dec["U_k"]

K_stat = 0.5 * (K_inc + K_dec)
s_K_stat = 0.5 * math.hypot(reg_inc["sk"], reg_dec["sk"])
U_K_stat = 0.5 * math.hypot(U_K_inc, U_K_dec)
rel_U_K_stat = U_K_stat / K_stat

# 核查项1：加卸载滞后差值与均值曲线拟合、反向回归（dy 对 F）对比
hysteresis_mm = [yd - yi for yi, yd in zip(y_inc_mm, y_dec_mm)]
y_avg_mm = [0.5 * (yi + yd) for yi, yd in zip(y_inc_mm, y_dec_mm)]
dy_avg_mm = [y - y_avg_mm[0] for y in y_avg_mm]
reg_avg = ols_fit([v * 1e-3 for v in dy_avg_mm], [f * 1e-3 for f in F_inc_mN])

inv_inc = ols_fit([f * 1e-3 for f in F_inc_mN], [v * 1e-3 for v in dy_inc_mm])
inv_dec = ols_fit([f * 1e-3 for f in F_dec_mN], [v * 1e-3 for v in dy_dec_mm])
K_inv_inc = 1.0 / inv_inc["k"]
sK_inv_inc = inv_inc["sk"] / (inv_inc["k"] ** 2)
K_inv_dec = 1.0 / inv_dec["k"]
sK_inv_dec = inv_dec["sk"] / (inv_dec["k"] ** 2)
K_inv_mean = 0.5 * (K_inv_inc + K_inv_dec)
U_K_inv_mean = 0.5 * reg_inc["t_factor"] * math.hypot(sK_inv_inc, sK_inv_dec)

# 核查项2：若 m=9 端点为同一次读数复用，评估协方差修正后的平均斜率不确定度
F_bar_N = statistics.mean([f * 1e-3 for f in F_inc_mN])
S_FF = sum((f * 1e-3 - F_bar_N) ** 2 for f in F_inc_mN)
endpoint_weight_share = ((F_inc_mN[-1] * 1e-3 - F_bar_N) ** 2) / S_FF
U_K_stat_shared_end = 0.5 * reg_inc["t_factor"] * math.sqrt(
    reg_inc["sk"] ** 2 + reg_dec["sk"] ** 2 + 2.0 * endpoint_weight_share * reg_inc["sk"] * reg_dec["sk"]
)

# 核查项3：逐差法独立复算（间隔 5g）
dy5_inc_mm = [y_inc_mm[i + 5] - y_inc_mm[i] for i in range(5)]
dy5_dec_mm = [y_dec_mm[i + 5] - y_dec_mm[i] for i in range(5)]
K_succ_inc = (5.0 * g_val) / statistics.mean(dy5_inc_mm)
K_succ_dec = (5.0 * g_val) / statistics.mean(dy5_dec_mm)

# 焦利秤游标尺单次读数不确定度（P=0.95）
delta_B_y_mm = prob * err_vernier_mm                # 0.019 mm
U_dy_single_mm = math.hypot(delta_B_y_mm, delta_B_y_mm)  # 两独立读数相减时约 0.0269 mm

# ==================== 第二部分：简谐振动周期动态法 ====================
dyn_cfg = data["part2_dynamic_oscillation"]
M_g = dyn_cfg["mass_weight_g"]                      # 22.53 g
M0_g = dyn_cfg["mass_spring_g"]                     # 14.25 g
periods = dyn_cfg["periods_per_measurement"]        # 10
raw_10T = dyn_cfg["time_10T_s"]
excluded_idx = set(dyn_cfg["excluded_1based_indices"])

# 电子天平单次测量不确定度（P=0.95）
U_M_g = prob * err_balance_g                        # 0.0095 g
U_M0_g = prob * err_balance_g                       # 0.0095 g
M_eff_g = M_g + P_factor * M0_g                     # 27.28 g
U_M_eff_g = math.hypot(U_M_g, P_factor * U_M0_g)    # 0.010014 g

M_kg = M_g * 1e-3
M0_kg = M0_g * 1e-3
M_eff_kg = M_eff_g * 1e-3
U_M_eff_kg = U_M_eff_g * 1e-3

# 原始 10 次统计与单轮肖维涅判别（n=10, c=1.96）
raw_mean_10T = statistics.mean(raw_10T)
raw_s_10T = statistics.stdev(raw_10T)
c_n10 = chauvenet["10"]
raw_lower_10T = raw_mean_10T - c_n10 * raw_s_10T
raw_upper_10T = raw_mean_10T + c_n10 * raw_s_10T

# 剔除第 2、10 次触发异常值后（n=8, df=7, t_0.95=2.36）
kept_10T = [v for i, v in enumerate(raw_10T, start=1) if i not in excluded_idx]
n_kept = len(kept_10T)
df_kept = n_kept - 1
mean_10T = statistics.mean(kept_10T)
s_10T = statistics.stdev(kept_10T)
sem_10T = s_10T / math.sqrt(n_kept)
c_n8 = chauvenet[str(n_kept)]
kept_lower_10T = mean_10T - c_n8 * s_10T
kept_upper_10T = mean_10T + c_n8 * s_10T

t_kept = t_by_df[str(df_kept)]                      # 2.36
delta_A_10T = t_kept * sem_10T
delta_B_10T = prob * err_timer_s                    # 0.00095 s
U_10T = math.hypot(delta_A_10T, delta_B_10T)

# 除以精确整数 10 折算单周期 T
mean_T = mean_10T / periods
s_T = s_10T / periods
sem_T = sem_10T / periods
delta_A_T = delta_A_10T / periods
delta_B_T = delta_B_10T / periods
U_T = U_10T / periods

# 动态法劲度系数 K2 = 4*pi^2*(M + M0/3) / T^2
K_dyn = 4.0 * (math.pi ** 2) * M_eff_kg / (mean_T ** 2)
rel_U_Meff = U_M_eff_kg / M_eff_kg
rel_U_2T = 2.0 * U_T / mean_T
rel_U_K_dyn = math.hypot(rel_U_Meff, rel_U_2T)
U_K_dyn = K_dyn * rel_U_K_dyn

share_Meff = (rel_U_Meff / rel_U_K_dyn) ** 2
share_T = (rel_U_2T / rel_U_K_dyn) ** 2
share_M_only = ((U_M_g * 1e-3 / M_eff_kg) / rel_U_K_dyn) ** 2
share_M0_only = (((P_factor * U_M0_g * 1e-3) / M_eff_kg) / rel_U_K_dyn) ** 2

# 备查：若不剔除第2、10次（保留全部 n=10）的结果
sem_raw_10T = raw_s_10T / math.sqrt(len(raw_10T))
U_raw_10T = math.hypot(t_by_df["9"] * sem_raw_10T, delta_B_10T)
T_raw_all = raw_mean_10T / periods
K_dyn_all10 = 4.0 * (math.pi ** 2) * M_eff_kg / (T_raw_all ** 2)
U_K_dyn_all10 = K_dyn_all10 * math.hypot(rel_U_Meff, 2.0 * (U_raw_10T / periods) / T_raw_all)

# 两种方法结果对比
diff_K = K_dyn - K_stat
U_diff_K = math.hypot(U_K_dyn, U_K_stat)
rel_diff_K = diff_K / K_stat

# ==================== Decimal 高精度独立复算核验 ====================
pi_dec = Decimal("3.14159265358979323846264338327950288419716939937510")
M_eff_dec = (Decimal(str(M_g)) + Decimal(str(M0_g)) / Decimal(3)) * Decimal("1e-3")
T_dec = sum(Decimal(str(v)) for v in kept_10T) / Decimal(len(kept_10T)) / Decimal(10)
K_dyn_dec = Decimal(4) * (pi_dec ** 2) * M_eff_dec / (T_dec ** 2)
assert abs(float(K_dyn_dec) - K_dyn) < 1e-12, f"Decimal 复算不一致: {K_dyn_dec} vs {K_dyn}"

mx_dec = sum(Decimal(str(v)) for v in dy_inc_mm) / Decimal(10) * Decimal("1e-3")
my_dec = sum(Decimal(str(m)) * Decimal(str(g_val)) for m in m_inc_g) / Decimal(10) * Decimal("1e-3")
sxx_dec = sum((Decimal(str(v)) * Decimal("1e-3") - mx_dec) ** 2 for v in dy_inc_mm)
sxy_dec = sum(
    (Decimal(str(v)) * Decimal("1e-3") - mx_dec) * (Decimal(str(m)) * Decimal(str(g_val)) * Decimal("1e-3") - my_dec)
    for m, v in zip(m_inc_g, dy_inc_mm)
)
K_inc_dec = sxy_dec / sxx_dec
assert abs(float(K_inc_dec) - K_inc) < 1e-12, f"静态斜率 Decimal 复算不一致: {K_inc_dec} vs {K_inc}"

# ==================== 生成 LaTeX 表格行与数值宏 ====================
inc_table_rows = [
    r"砝码质量 $m/(10^{-3}\,\mathrm{kg})$ & " + " & ".join(str(m) for m in m_inc_g) + r" \\",
    r"弹簧长度 $y_+/(10^{-3}\,\mathrm m)$ & " + " & ".join(f"{y:.2f}" for y in y_inc_mm) + r" \\",
    r"外力 $F/(10^{-3}\,\mathrm N)$ & " + " & ".join(f"{f:.3f}" for f in F_inc_mN) + r" \\",
    r"伸长量 $\Delta y_+/(10^{-3}\,\mathrm m)$ & " + " & ".join(f"{dy:.2f}" for dy in dy_inc_mm) + r" \\",
]
dec_table_rows = [
    r"砝码质量 $m/(10^{-3}\,\mathrm{kg})$ & " + " & ".join(str(m) for m in m_dec_rec_g) + r" \\",
    r"弹簧长度 $y_-/(10^{-3}\,\mathrm m)$ & " + " & ".join(f"{y:.2f}" for y in y_dec_rec_mm) + r" \\",
    r"外力 $F/(10^{-3}\,\mathrm N)$ & " + " & ".join(f"{f:.3f}" for f in F_dec_rec_mN) + r" \\",
    r"伸长量 $\Delta y_-/(10^{-3}\,\mathrm m)$ & " + " & ".join(f"{dy:.2f}" for dy in dy_dec_rec_mm) + r" \\",
]

period_cells_10T = [
    f"{v:.3f}" + (r"$^{*}$" if i in excluded_idx else "")
    for i, v in enumerate(raw_10T, start=1)
]
period_cells_T = [
    f"{v / periods:.4f}" + (r"$^{*}$" if i in excluded_idx else "")
    for i, v in enumerate(raw_10T, start=1)
]
period_table_rows = [
    r"测量次数 $i$ & " + " & ".join(str(i) for i in range(1, 11)) + r" \\",
    r"\midrule",
    r"$10T_i/\mathrm s$ & " + " & ".join(period_cells_10T) + r" \\",
    r"$T_i/\mathrm s$ & " + " & ".join(period_cells_T) + r" \\",
]

macro("IncTableRows", "\n".join(inc_table_rows))
macro("DecTableRows", "\n".join(dec_table_rows))
macro("PeriodTableRows", "\n".join(period_table_rows))

inc_coords = " ".join(f"({dx:.2f},{f:.3f})" for dx, f in zip(dy_inc_mm, F_inc_mN))
dec_coords = " ".join(f"({dx:.2f},{f:.3f})" for dx, f in zip(dy_dec_mm, F_dec_mN))
macro("IncPlotCoords", inc_coords)
macro("DecPlotCoords", dec_coords)

# 静态法数值宏
macro("YZeroInc", f"{y0_inc_mm:.2f}")
macro("YZeroDec", f"{y0_dec_mm:.2f}")
macro("VernierDeltaB", f"{delta_B_y_mm:.3f}")
macro("KInc", f"{K_inc:.4f}")
macro("KIncSD", f"{reg_inc['sk']:.5f}")
macro("KIncU", f"{U_K_inc:.4f}")
macro("KIncFinal", f"({K_inc:.3f}\\pm {U_K_inc:.3f})")
macro("AInc", f"{reg_inc['a'] * 1e3:.4f}")
macro("AIncAbs", f"{abs(reg_inc['a'] * 1e3):.4f}")
macro("AIncSD", f"{reg_inc['sa'] * 1e3:.4f}")
macro("SEInc", f"{reg_inc['se'] * 1e3:.3f}")
macro("RTwoInc", f"{reg_inc['r2']:.4f}")
macro("RInc", f"{reg_inc['r']:.4f}")

macro("KDec", f"{K_dec:.4f}")
macro("KDecSD", f"{reg_dec['sk']:.5f}")
macro("KDecU", f"{U_K_dec:.4f}")
macro("KDecFinal", f"({K_dec:.3f}\\pm {U_K_dec:.3f})")
macro("ADec", f"{reg_dec['a'] * 1e3:.4f}")
macro("ADecAbs", f"{abs(reg_dec['a'] * 1e3):.4f}")
macro("ADecSD", f"{reg_dec['sa'] * 1e3:.4f}")
macro("SEDec", f"{reg_dec['se'] * 1e3:.3f}")
macro("RTwoDec", f"{reg_dec['r2']:.4f}")
macro("RDec", f"{reg_dec['r']:.4f}")

macro("KStat", f"{K_stat:.4f}")
macro("KStatSD", f"{s_K_stat:.4f}")
macro("KStatU", f"{U_K_stat:.4f}")
macro("KStatFinal", f"({K_stat:.3f}\\pm {U_K_stat:.3f})")
macro("KStatRelU", f"{100.0 * rel_U_K_stat:.2f}\\%")

# 动态法数值宏
macro("MassM", f"{M_g:.2f}")
macro("MassMZero", f"{M0_g:.2f}")
macro("MassUM", f"{U_M_g:.4f}")
macro("MassFinalM", f"({M_g:.2f}\\pm 0.01)")
macro("MassFinalMZero", f"({M0_g:.2f}\\pm 0.01)")
macro("MassEff", f"{M_eff_g:.2f}")
macro("MassEffU", f"{U_M_eff_g:.4f}")
macro("MassEffFinal", f"({M_eff_g:.2f}\\pm 0.01)")

macro("RawTenTMean", f"{raw_mean_10T:.4f}")
macro("RawTenTSD", f"{raw_s_10T:.4f}")
macro("RawTenTLower", f"{raw_lower_10T:.4f}")
macro("RawTenTUpper", f"{raw_upper_10T:.4f}")

macro("TenTMean", f"{mean_10T:.4f}")
macro("TenTSD", f"{s_10T:.5f}")
macro("TenTSEM", f"{sem_10T:.5f}")
macro("TenTDeltaA", f"{delta_A_10T:.5f}")
macro("TenTDeltaB", f"{delta_B_10T:.5f}")
macro("TenTU", f"{U_10T:.5f}")
macro("TenTFinal", f"({mean_10T:.3f}\\pm {U_10T:.3f})")
macro("KeptTenTLower", f"{kept_lower_10T:.4f}")
macro("KeptTenTUpper", f"{kept_upper_10T:.4f}")

macro("TMean", f"{mean_T:.5f}")
macro("TSD", f"{s_T:.5f}")
macro("TSEM", f"{sem_T:.5f}")
macro("TU", f"{U_T:.5f}")
macro("TFinal", f"({mean_T:.4f}\\pm {U_T:.4f})")

macro("KDyn", f"{K_dyn:.4f}")
macro("KDynU", f"{U_K_dyn:.4f}")
macro("KDynFinal", f"({K_dyn:.3f}\\pm {U_K_dyn:.3f})")
macro("KDynRelU", f"{100.0 * rel_U_K_dyn:.2f}\\%")

macro("KDiff", f"+{diff_K:.4f}")
macro("KDiffU", f"{U_diff_K:.4f}")
macro("KDiffFinal", f"(+{diff_K:.3f}\\pm {U_diff_K:.3f})")
macro("KRelDiff", f"+{100.0 * rel_diff_K:.2f}\\%")

results = {
    "part1_static": {
        "y0_inc_mm": y0_inc_mm,
        "y0_dec_mm": y0_dec_mm,
        "delta_B_vernier_mm": delta_B_y_mm,
        "U_dy_single_mm": U_dy_single_mm,
        "hysteresis_dec_minus_inc_mm": hysteresis_mm,
        "regression_loading_F_vs_dy": reg_inc,
        "regression_unloading_F_vs_dy": reg_dec,
        "K_inc_N_m": K_inc,
        "U_K_inc_N_m": U_K_inc,
        "K_dec_N_m": K_dec,
        "U_K_dec_N_m": U_K_dec,
        "K_stat_N_m": K_stat,
        "s_K_stat_N_m": s_K_stat,
        "U_K_stat_N_m": U_K_stat,
        "rel_U_K_stat": rel_U_K_stat,
        "cross_checks": {
            "fit_mean_curve_K_N_m": reg_avg["k"],
            "fit_mean_curve_U_K_N_m": reg_avg["U_k"],
            "inverse_fit_dy_vs_F_K_mean_N_m": K_inv_mean,
            "inverse_fit_dy_vs_F_U_K_N_m": U_K_inv_mean,
            "shared_m9_endpoint_U_K_stat_N_m": U_K_stat_shared_end,
            "successive_diff_5g_K_inc_N_m": K_succ_inc,
            "successive_diff_5g_K_dec_N_m": K_succ_dec,
        },
    },
    "part2_dynamic": {
        "M_g": M_g,
        "U_M_g": U_M_g,
        "M0_g": M0_g,
        "U_M0_g": U_M0_g,
        "P_factor": P_factor,
        "M_eff_g": M_eff_g,
        "U_M_eff_g": U_M_eff_g,
        "raw_n": len(raw_10T),
        "raw_mean_10T_s": raw_mean_10T,
        "raw_s_10T_s": raw_s_10T,
        "raw_chauvenet_interval_s": [raw_lower_10T, raw_upper_10T],
        "excluded_1based_indices": sorted(excluded_idx),
        "kept_n": n_kept,
        "kept_10T_s": kept_10T,
        "mean_10T_s": mean_10T,
        "s_10T_s": s_10T,
        "sem_10T_s": sem_10T,
        "kept_chauvenet_interval_s": [kept_lower_10T, kept_upper_10T],
        "t_0p95_df7": t_kept,
        "delta_A_10T_s": delta_A_10T,
        "delta_B_10T_s": delta_B_10T,
        "U_10T_s": U_10T,
        "mean_T_s": mean_T,
        "s_T_s": s_T,
        "sem_T_s": sem_T,
        "U_T_s": U_T,
        "K_dyn_N_m": K_dyn,
        "U_K_dyn_N_m": U_K_dyn,
        "rel_U_K_dyn": rel_U_K_dyn,
        "variance_budget_shares": {
            "T": share_T,
            "M_eff_total": share_Meff,
            "M_only": share_M_only,
            "M0_only": share_M0_only,
        },
        "alternative_keep_all_10": {
            "K_dyn_N_m": K_dyn_all10,
            "U_K_dyn_N_m": U_K_dyn_all10,
        },
    },
    "comparison": {
        "diff_K_dyn_minus_stat_N_m": diff_K,
        "U_diff_K_N_m": U_diff_K,
        "rel_diff_vs_stat": rel_diff_K,
    },
}

(root / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(root / "results.tex").write_text(
    "% calculate.py 自动生成；请修改 data.json 后重新运行。\n" + "\n".join(tex_lines) + "\n",
    encoding="utf-8",
)
print(json.dumps(results, ensure_ascii=False, indent=2))
