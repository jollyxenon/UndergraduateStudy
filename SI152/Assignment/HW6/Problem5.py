import numpy as np


def fw_subproblem(x: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, float]:
    """
    求解 Frank-Wolfe 线性子问题: min_{s in Delta_n} <x - b, s>
    返回 (s(x), G(x))，其中 G(x) = <x - b, x - s(x)>。
    出现平局时，np.argmin 默认返回最小的下标。
    """
    grad = x - b
    min_idx = int(np.argmin(grad))
    s = np.zeros_like(x)
    s[min_idx] = 1.0
    gap = float(np.dot(grad, x - s))
    return s, gap


def frank_wolfe_solver(
    b: np.ndarray, tol: float = 1e-6
) -> tuple[np.ndarray, int, float, float]:
    """
    使用步长 gamma_k = 2 / (k + 2) 求解单纯形上的二次极小化问题。
    在首次满足 G(x^k) <= tol 的 k >= 0 处停止。
    """
    n = len(b)
    x = np.full(n, 1.0 / n, dtype=np.float64)
    k = 0

    while True:
        s, gap = fw_subproblem(x, b)
        if gap <= tol:
            break
        gamma = 2.0 / (k + 2)
        x = (1.0 - gamma) * x + gamma * s
        k += 1

    obj_val = 0.5 * float(np.dot(x - b, x - b))
    return x, k, obj_val, gap


def bisection_projection(
    b: np.ndarray, tol: float = 1e-10
) -> tuple[np.ndarray, float]:
    """
    通过二分法寻找 mu，使得 |sum_i max{b_i - mu, 0} - 1| <= tol，
    并返回精确投影解近似 x_hat。
    """
    # g(mu) = sum_i max(b_i - mu, 0) - 1 单调非增
    # 当 mu = min(b) - 1 时，每项 >= 1，故 g(low) >= n - 1 >= 0
    # 当 mu = max(b) 时，每项 <= 0，故 g(high) = -1 < 0
    low = float(np.min(b)) - 1.0
    high = float(np.max(b))

    while True:
        mu = 0.5 * (low + high)
        x_hat = np.maximum(b - mu, 0.0)
        residual = float(np.sum(x_hat)) - 1.0
        if abs(residual) <= tol:
            break
        if residual > 0.0:
            low = mu
        else:
            high = mu

    return x_hat, mu


def main() -> None:
    n = 100
    b = np.arange(1, n + 1, dtype=np.float64) / n

    # 运行 Frank-Wolfe 求解器与二分法求解器
    x_k, k, f_k, gap_k = frank_wolfe_solver(b, tol=1e-6)
    x_hat, mu = bisection_projection(b, tol=1e-10)

    # 计算最终迭代点与精确投影解的 L2 距离
    dist = float(np.linalg.norm(x_k - x_hat, ord=2))

    print(f"Bisection multiplier mu      : {mu:.12f}")
    print(f"Frank-Wolfe updates (k)      : {k}")
    print(f"Final objective value f(x^k) : {f_k:.12f}")
    print(f"Final FW gap G(x^k)          : {gap_k:.6e}")
    print(f"Distance ||x^k - x_hat||_2   : {dist:.6e}")


if __name__ == "__main__":
    main()