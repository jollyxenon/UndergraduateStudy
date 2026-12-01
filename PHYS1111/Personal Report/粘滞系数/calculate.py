"""根据本次落球法实测数据计算课程口径下的直径、下落时间、终端速度、黏度、雷诺数与温度拟合参数，生成 results.json 与 results.tex。"""
import json
import math
import statistics
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 40

root = Path(__file__).resolve().parent
data = json.loads((root / "data.json").read_text(encoding="utf-8"))

P = data["probability"]
c_n5 = data["chauvenet_factor_n5"]
t_factors = data["course_t_factors"]

params = data["given_parameters"]
rho = params["ball_density_kg_m3"]
rho0 = params["liquid_density_kg_m3"]
D = params["tube_inner_diameter_m"]
L = params["fall_distance_m"]
g = params["gravity_m_s2"]

inst = data["instruments"]
delta_inst_d = inst["micrometer_error_mm"]
d0 = inst["micrometer_zero_error_mm"]
delta_inst_t = inst["stopwatch_error_s"]

tex = []


def command(name: str, value: str) -> None:
    tex.append(f"\\newcommand{{\\{name}}}{{{value}}}")


def table_rows(name: str, rows: list[list[str]]) -> None:
    command(name, "\n" + "\n".join(" & ".join(row) + r" \\" for row in rows))


# 1. 小球直径 d 的统计与不确定度（单位：mm）
d_raw = [x - d0 for x in data["diameter_mm"]]
n_d = len(d_raw)
d_mean_mm = statistics.mean(d_raw)
d_s_mm = statistics.stdev(d_raw)
d_lo_mm = d_mean_mm - c_n5 * d_s_mm
d_hi_mm = d_mean_mm + c_n5 * d_s_mm
d_excluded = [i + 1 for i, x in enumerate(d_raw) if x < d_lo_mm or x > d_hi_mm]
d_sem_mm = d_s_mm / math.sqrt(n_d)
t_d = t_factors[str(n_d)]
d_delta_A_mm = t_d * d_sem_mm
d_delta_B_mm = P * delta_inst_d
d_U_mm = math.hypot(d_delta_A_mm, d_delta_B_mm)
d_rel_U = d_U_mm / d_mean_mm

d_mean_m = d_mean_mm * 1e-3
d_U_m = d_U_mm * 1e-3
wall_factor = 1.0 + 2.4 * d_mean_m / D
# 对完整管壁修正公式求导：d(ln eta)/d(ln d) = (2 + 2.4 d / D) / (1 + 2.4 d / D)
alpha_d = (2.0 + 2.4 * d_mean_m / D) / wall_factor
eta_rel_U_from_d = alpha_d * d_rel_U

diameter_result = {
    "raw_mm": d_raw,
    "n": n_d,
    "mean_mm": d_mean_mm,
    "s_mm": d_s_mm,
    "sem_mm": d_sem_mm,
    "chauvenet_range_mm": [d_lo_mm, d_hi_mm],
    "excluded_indices": d_excluded,
    "t_factor": t_d,
    "delta_A_mm": d_delta_A_mm,
    "delta_B_mm": d_delta_B_mm,
    "U_mm": d_U_mm,
    "relative_U": d_rel_U,
    "wall_correction_factor": wall_factor,
    "eta_log_sensitivity_d": alpha_d,
    "eta_rel_U_from_d": eta_rel_U_from_d,
}

command("DMeanMM", f"{d_mean_mm:.3f}")
command("DSdMM", f"{d_s_mm:.5f}")
command("DSemMM", f"{d_sem_mm:.5f}")
command("DLoMM", f"{d_lo_mm:.5f}")
command("DHiMM", f"{d_hi_mm:.5f}")
command("DDeltaAMM", f"{d_delta_A_mm:.5f}")
command("DDeltaBMM", f"{d_delta_B_mm:.4f}")
command("DUMM", f"{d_U_mm:.5f}")
command("DFinalMM", f"({d_mean_mm:.3f}\\pm {d_U_mm:.3f})")
command("DRelU", f"{100.0 * d_rel_U:.2f}\\%")
command("WallFactor", f"{wall_factor:.5f}")
command("AlphaD", f"{alpha_d:.5f}")

# 2. 各温度下下落时间、速度、黏度与雷诺数
delta_B_t = P * delta_inst_t
temp_results = []
raw_time_rows = []
stat_time_rows = []
viscosity_rows = []
conclusion_items = []
plot_eta_coords = []
plot_lneta_coords = []

Ts = []
lnetas = []
etas = []

for entry in data["temperature_series"]:
    T = entry["temp_C"]
    raw_t = entry["time_s"]
    raw_mean = statistics.mean(raw_t)
    raw_s = statistics.stdev(raw_t)
    lo = raw_mean - c_n5 * raw_s
    hi = raw_mean + c_n5 * raw_s
    excluded = [i + 1 for i, v in enumerate(raw_t) if v < lo or v > hi]
    kept = [v for i, v in enumerate(raw_t, start=1) if i not in excluded]

    n = len(kept)
    t_bar = statistics.mean(kept)
    s_t = statistics.stdev(kept)
    sem_t = s_t / math.sqrt(n)
    tf = t_factors[str(n)]
    delta_A_t = tf * sem_t
    U_t = math.hypot(delta_A_t, delta_B_t)
    rel_U_t = U_t / t_bar

    v0 = L / t_bar
    U_v0 = v0 * rel_U_t

    eta = (rho - rho0) * g * (d_mean_m ** 2) * t_bar / (18.0 * L * wall_factor)
    rel_U_eta = math.hypot(eta_rel_U_from_d, rel_U_t)
    U_eta = eta * rel_U_eta

    Re = v0 * d_mean_m * rho0 / eta
    oseen_factor = 1.0 + 3.0 * Re / 16.0
    eta_oseen = eta / oseen_factor

    ln_eta = math.log(eta)
    U_ln_eta = rel_U_eta

    share_t = (rel_U_t ** 2) / (rel_U_eta ** 2)
    share_d = (eta_rel_U_from_d ** 2) / (rel_U_eta ** 2)

    # 修约：不确定度首位为 1 或 2 时保留两位有效数字（0.001 Pa·s），首位 >= 3 时保留一位有效数字（0.01 Pa·s）
    first_digit = int(f"{U_eta:.1e}"[0])
    if first_digit in (1, 2):
        eta_final_str = f"({eta:.3f}\\pm {U_eta:.3f})"
        eta_1sig_str = f"({eta:.2f}\\pm {U_eta:.2f})"
    else:
        eta_final_str = f"({eta:.2f}\\pm {U_eta:.2f})"
        eta_1sig_str = eta_final_str

    # 若保留全部 5 次不剔除的备查值
    eta_unscreened = (rho - rho0) * g * (d_mean_m ** 2) * raw_mean / (18.0 * L * wall_factor)

    # 弛豫时间 tau = rho * d^2 / (18 * eta * wall_factor)
    tau_s = rho * (d_mean_m ** 2) / (18.0 * eta * wall_factor)

    item = {
        "temp_C": T,
        "raw_time_s": raw_t,
        "raw_mean_s": raw_mean,
        "raw_s_s": raw_s,
        "chauvenet_range_s": [lo, hi],
        "excluded_indices": excluded,
        "kept_time_s": kept,
        "n": n,
        "t_bar_s": t_bar,
        "s_t_s": s_t,
        "sem_t_s": sem_t,
        "t_factor": tf,
        "delta_A_t_s": delta_A_t,
        "delta_B_t_s": delta_B_t,
        "U_t_s": U_t,
        "rel_U_t": rel_U_t,
        "v0_m_s": v0,
        "U_v0_m_s": U_v0,
        "v0_mm_s": v0 * 1e3,
        "U_v0_mm_s": U_v0 * 1e3,
        "eta_Pa_s": eta,
        "U_eta_Pa_s": U_eta,
        "rel_U_eta": rel_U_eta,
        "eta_final_tex": eta_final_str,
        "eta_1sig_tex": eta_1sig_str,
        "Re": Re,
        "oseen_3Re_16": 3.0 * Re / 16.0,
        "eta_oseen_Pa_s": eta_oseen,
        "ln_eta": ln_eta,
        "U_ln_eta": U_ln_eta,
        "variance_share_t": share_t,
        "variance_share_d": share_d,
        "eta_all5_Pa_s": eta_unscreened,
        "relaxation_tau_ms": tau_s * 1e3,
        "99pct_accel_dist_mm": v0 * 5.0 * tau_s * 1e3,
    }
    temp_results.append(item)

    cells = [f"{T:.1f}"] + [
        f"{v:.2f}" + (r"$^{*}$" if idx + 1 in excluded else "")
        for idx, v in enumerate(raw_t)
    ] + [
        f"[{lo:.3f}, {hi:.3f}]",
        f"剔除第{excluded[0]}次" if excluded else "全部保留",
    ]
    raw_time_rows.append(cells)

    stat_time_rows.append([
        f"{T:.1f}",
        str(n),
        f"{t_bar:.3f}",
        f"{s_t:.4f}",
        f"{sem_t:.4f}",
        f"{tf:.2f}",
        f"{delta_A_t:.4f}",
        f"{U_t:.4f}",
        f"{v0 * 1e3:.4f}",
        f"{U_v0 * 1e3:.4f}",
    ])

    viscosity_rows.append([
        f"{T:.1f}",
        f"{eta:.4f}",
        f"{U_eta:.4f}",
        f"${eta_final_str}$",
        f"{100.0 * rel_U_eta:.2f}\\%",
        f"{Re:.4f}",
        f"${ln_eta:.4f}$",
    ])

    conclusion_items.append([
        f"{T:.1f}",
        f"${eta_final_str}$",
        f"{100.0 * rel_U_eta:.2f}\\%",
    ])

    plot_eta_coords.append(f"({T:.1f},{eta:.5f}) +- (0,{U_eta:.5f})")
    plot_lneta_coords.append(f"({T:.1f},{ln_eta:.5f}) +- (0,{U_ln_eta:.5f})")

    Ts.append(T)
    etas.append(eta)
    lnetas.append(ln_eta)

# 3. 温度关系线性回归：ln(eta / Pa·s) = a + b * T (T 单位：℃)
m_pts = len(Ts)
T_mean = statistics.mean(Ts)
y_mean = statistics.mean(lnetas)
Sxx = sum((x - T_mean) ** 2 for x in Ts)
Sxy = sum((x - T_mean) * (y - y_mean) for x, y in zip(Ts, lnetas))
Syy = sum((y - y_mean) ** 2 for y in lnetas)

b = Sxy / Sxx
a = y_mean - b * T_mean
residuals_ln = [y - (a + b * x) for x, y in zip(Ts, lnetas)]
se_ln = math.sqrt(sum(r ** 2 for r in residuals_ln) / (m_pts - 2))
sb = se_ln / math.sqrt(Sxx)
sa = se_ln * math.sqrt(1.0 / m_pts + (T_mean ** 2) / Sxx)
R2_ln = (Sxy ** 2) / (Sxx * Syy)
r_ln = math.copysign(math.sqrt(R2_ln), Sxy)

t_fit = t_factors[str(m_pts - 1)]  # nu = m_pts - 2 = 4 -> 对应课程表中 n=5 列的 2.78
# 注意课程 t 表按测量次数 n 列表（自由度 nu = n - 1），此处自由度 nu = m - 2 = 4，对应 n = nu + 1 = 5，t_0.95 = 2.78
U_b = t_fit * sb
# 共用小球直径 d 对 ln(eta) 为整体常数平移，对斜率 b 灵敏度严格为 0，对截距 a 贡献 eta_rel_U_from_d
U_a_stat = t_fit * sa
U_a = math.hypot(U_a_stat, eta_rel_U_from_d)

# 原始黏度尺度下的拟合值与残差
eta_hat = [math.exp(a + b * x) for x in Ts]
residuals_eta = [y - yh for y, yh in zip(etas, eta_hat)]
max_abs_res_eta = max(abs(r) for r in residuals_eta)
rmse_eta = math.sqrt(sum(r ** 2 for r in residuals_eta) / (m_pts - 2))
decay_per_C = 1.0 - math.exp(b)

# 补充核验：阿伦尼乌斯关系 ln(eta) = A + B / T_K
inv_TK = [1.0 / (x + 273.15) for x in Ts]
inv_mean = statistics.mean(inv_TK)
Sxx_arr = sum((x - inv_mean) ** 2 for x in inv_TK)
Sxy_arr = sum((x - inv_mean) * (y - y_mean) for x, y in zip(inv_TK, lnetas))
B_arr = Sxy_arr / Sxx_arr
A_arr = y_mean - B_arr * inv_mean
R2_arr = (Sxy_arr ** 2) / (Sxx_arr * Syy)
Ea_kJ_mol = B_arr * 8.314462618 / 1000.0

# 4. Decimal 独立高精度复算代表组（22.0 ℃，改用直接代入 t_bar 不经过 v0）
d_dec = sum(Decimal(str(x)) for x in data["diameter_mm"]) / Decimal(5) * Decimal("1e-3")
t22_dec = sum(Decimal(str(x)) for x in data["temperature_series"][1]["time_s"]) / Decimal(5)
eta22_dec = (
    (Decimal("7800") - Decimal("950"))
    * Decimal("9.794")
    * (d_dec ** 2)
    * t22_dec
    / (Decimal(18) * Decimal("0.05") * (Decimal(1) + Decimal("2.4") * d_dec / Decimal("0.02")))
)
diff_22 = abs(float(eta22_dec) - temp_results[1]["eta_Pa_s"])

# 导出 LaTeX 宏与表格
table_rows("RawTimeRows", raw_time_rows)
table_rows("StatTimeRows", stat_time_rows)
table_rows("ViscosityRows", viscosity_rows)

# 结论紧凑双行横向汇总表或列表宏
command("EtaPlotCoords", " ".join(plot_eta_coords))
command("LnEtaPlotCoords", " ".join(plot_lneta_coords))
command("FitA", f"{a:.4f}")
command("FitASD", f"{sa:.4f}")
command("FitAU", f"{U_a:.2f}")
command("FitAFinal", f"({a:.2f}\\pm {U_a:.2f})")
command("FitB", f"{b:.5f}")
command("FitBAbs", f"{abs(b):.5f}")
command("FitBSD", f"{sb:.5f}")
command("FitBU", f"{U_b:.4f}")
command("FitBFinal", f"({b:.4f}\\pm {U_b:.4f})")
command("FitRTwo", f"{R2_ln:.4f}")
command("FitR", f"{r_ln:.4f}")
command("FitSeLn", f"{se_ln:.4f}")
command("MaxAbsResEta", f"{max_abs_res_eta:.4f}")
command("DecayPerC", f"{100.0 * decay_per_C:.2f}\\%")

# 代表组 22.0 ℃ 与 20.0 ℃ 宏（LaTeX 宏名仅使用字母）
r20 = temp_results[0]
r22 = temp_results[1]
r30 = temp_results[-1]
command("TTwentyRawMean", f"{r20['raw_mean_s']:.3f}")
command("TTwentyRawSD", f"{r20['raw_s_s']:.4f}")
command("TTwentyHi", f"{r20['chauvenet_range_s'][1]:.3f}")
command("TTwentyMean", f"{r20['t_bar_s']:.3f}")
command("TTwentySD", f"{r20['s_t_s']:.4f}")
command("TTwentyU", f"{r20['U_t_s']:.4f}")
command("TTwentyTwoMean", f"{r22['t_bar_s']:.3f}")
command("TTwentyTwoSD", f"{r22['s_t_s']:.4f}")
command("TTwentyTwoSem", f"{r22['sem_t_s']:.4f}")
command("TTwentyTwoDeltaA", f"{r22['delta_A_t_s']:.4f}")
command("TTwentyTwoU", f"{r22['U_t_s']:.4f}")
command("TTwentyTwoFinal", f"({r22['t_bar_s']:.2f}\\pm {r22['U_t_s']:.2f})")
command("VTwentyTwoMM", f"{r22['v0_mm_s']:.4f}")
command("VTwentyTwoUMM", f"{r22['U_v0_mm_s']:.4f}")
command("VTwentyTwoFinalMM", f"({r22['v0_mm_s']:.2f}\\pm {r22['U_v0_mm_s']:.2f})")
command("EtaTwentyTwo", f"{r22['eta_Pa_s']:.4f}")
command("EtaTwentyTwoU", f"{r22['U_eta_Pa_s']:.4f}")
command("EtaTwentyTwoFinal", r22["eta_final_tex"])
command("ReTwentyTwo", f"{r22['Re']:.4f}")
command("TauThirtyMS", f"{r30['relaxation_tau_ms']:.2f}")
command("FiveTauThirtyMS", f"{5.0 * r30['relaxation_tau_ms']:.2f}")
command("AccelDistThirtyMM", f"{r30['99pct_accel_dist_mm']:.2f}")

# 6组最终结果宏
temp_words = {
    20: "Twenty",
    22: "TwentyTwo",
    24: "TwentyFour",
    26: "TwentySix",
    28: "TwentyEight",
    30: "Thirty",
}
for item in temp_results:
    tag = "EtaFinal" + temp_words[int(item["temp_C"])]
    command(tag, item["eta_final_tex"])
    command(tag + "Rel", f"{100.0 * item['rel_U_eta']:.2f}\\%")

summary = {
    "policy": data["parameter_policy"],
    "diameter": diameter_result,
    "temperature_series": temp_results,
    "exponential_fit_ln_eta_vs_T_C": {
        "m": m_pts,
        "dof": m_pts - 2,
        "t_095": t_fit,
        "a": a,
        "s_a": sa,
        "U_a_stat": U_a_stat,
        "U_a_shared_d": eta_rel_U_from_d,
        "U_a": U_a,
        "b_per_C": b,
        "s_b_per_C": sb,
        "U_b_per_C": U_b,
        "R2": R2_ln,
        "r": r_ln,
        "se_ln": se_ln,
        "residuals_ln": residuals_ln,
        "eta_hat_Pa_s": eta_hat,
        "residuals_eta_Pa_s": residuals_eta,
        "max_abs_residual_eta_Pa_s": max_abs_res_eta,
        "rmse_eta_Pa_s": rmse_eta,
        "relative_decrease_per_C": decay_per_C,
    },
    "arrhenius_check_ln_eta_vs_inv_TK": {
        "A": A_arr,
        "B_K": B_arr,
        "R2": R2_arr,
        "apparent_activation_energy_kJ_mol": Ea_kJ_mol,
    },
    "decimal_verification": {
        "T22_eta_decimal": str(eta22_dec),
        "abs_diff_vs_float": diff_22,
    },
}

(root / "results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(root / "results.tex").write_text(
    "% calculate.py 自动生成；请修改 data.json 后重新运行。\n" + "\n".join(tex) + "\n",
    encoding="utf-8",
)
print("Calculation completed. Decimal diff at 22C:", diff_22)
