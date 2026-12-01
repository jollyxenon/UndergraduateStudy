# SI140A Midterm Cheat Sheet

## 分布

| 分布记号                    | 物理含义                     |                          PMF $P(X=k)$                           |   PGF $g_X(t) = \text{E}[t^X]$    |  $\text{E}[X]$   |                 $\text{Var}(X)$                  | 核心特性                                             |
| :-------------------------- | :--------------------------- | :-------------------------------------------------------------: | :-------------------------------: | :--------------: | :----------------------------------------------: | :--------------------------------------------------- |
| $\text{Bern}(p)$            | 单次试验成功指示             |                          $p^k q^{1-k}$                          |             $q + pt$              |       $p$        |                       $pq$                       | $I_A^m = I_A$ ($m\ge 1$)                             |
| $\text{Bin}(n,p)$           | $n$ 次实验，总成功数         |                    $\binom{n}{k}p^k q^{n-k}$                    |           $(q + pt)^n$            |       $np$       |                      $npq$                       | $n-X \sim \text{Bin}(n,q)$                           |
| $\text{FS}(p)$              | 首次成功总次数               |                           $p q^{k-1}$                           |        $\dfrac{pt}{1-qt}$         |  $\dfrac{1}{p}$  |                 $\dfrac{q}{p^2}$                 | $Y_{\text{FS}} = 1 + X_{\text{Geom}}$，$P(Y>k)=q^k$  |
| $\text{Geom}(p)$            | 首次成功前失败数             |                             $p q^k$                             |         $\dfrac{p}{1-qt}$         |  $\dfrac{q}{p}$  |                 $\dfrac{q}{p^2}$                 | 唯一离散无记忆：$P(X\ge n+k\mid X\ge k)=P(X\ge n)$   |
| $\text{NBin}(r,p)$          | $r$ 成功前，失败数           |                   $\binom{k+r-1}{r-1}p^r q^k$                   | $\left(\frac{p}{1 - qt}\right)^r$ |  $\frac{rq}{p}$  |                 $\frac{rq}{p^2}$                 |                                                      |
| $\text{HGeom}(w,b,n)$       | $w$ 白 $b$ 黑抽 $n$ 个，白数 |       $\frac{\binom{w}{k}\binom{b}{n-k}}{\binom{w+b}{n}}$       |                 —                 | $n\frac{w}{w+b}$ | $n\frac{w}{w+b}\frac{b}{w+b}\frac{w+b-n}{w+b-1}$ | 与 $\text{HGeom}(n,w+b-n,w)$ 同分布                  |
| $\text{NHGeom}(w,b,r)$      | $r$ 白前，黑数               | $\frac{\binom{r+k-1}{r-1}\binom{w+b-r-k}{w-r}}{\binom{w+b}{w}}$ |                 —                 | $\frac{br}{w+1}$ |     $\frac{br(w+b+1)(w-r+1)}{(w+1)^2(w+2)}$      |                                                      |
| $\text{Pois}(\lambda)$      | 稀有事件发生计数             |               $e^{-\lambda}\frac{\lambda^k}{k!}$                |        $e^{\lambda(t-1)}$         |    $\lambda$     |                    $\lambda$                     | 阶乘矩 $\text{E}[\binom{X}{k}]=\frac{\lambda^k}{k!}$ |
| $\text{DUnif}\{1,\dots,m\}$ | 离散均匀                     |                         $\dfrac{1}{m}$                          |    $\dfrac{t(1-t^m)}{m(1-t)}$     | $\dfrac{m+1}{2}$ |               $\dfrac{m^2-1}{12}$                | 支撑为任意 $m$ 点集 $C$ 时 $H(X)=\log_2 m$           |
| $\text{Zipf}(\alpha)$       | 长尾分布（$\alpha>0$）       |           $\dfrac{k^{-(\alpha+1)}}{\zeta(\alpha+1)}$            |                 —                 |        —         |                        —                         | $\zeta(s)=\sum_{j=1}^\infty j^{-s}$                  |

- 同分布合并与条件拆分：
  - $X\sim\text{Bin}(n,p) \perp Y\sim\text{Bin}(m,p) \implies X+Y\sim\text{Bin}(n+m,p)$，且 $X\mid (X+Y=r) \sim \text{HGeom}(n,m,r)$
  - $X\sim\text{Pois}(\lambda_1) \perp Y\sim\text{Pois}(\lambda_2) \implies X+Y\sim\text{Pois}(\lambda_1+\lambda_2)$，且 $X\mid (X+Y=n) \sim \text{Bin}\!\left(n,\frac{\lambda_1}{\lambda_1+\lambda_2}\right)$
  - $X\sim\text{NBin}(r_1,p) \perp Y\sim\text{NBin}(r_2,p) \implies X+Y\sim\text{NBin}(r_1+r_2,p)$
- 极限近似：$\text{HGeom}(w,b,n) \xrightarrow{w+b\to\infty,\ \frac{w}{w+b}\to p,\ n\text{ 固定}} \text{Bin}(n,p)$（若 $n$ 随 $w+b$ 同阶增长则不收敛）；$\text{Bin}(n,p) \xrightarrow{n\to\infty,\ np\to\lambda} \text{Pois}(\lambda)$
- 等待时间与二项对偶：若 $T_r = r + X$（其中 $X\sim\text{NBin}(r,p)$，故 $T_r$ 为第 $r$ 次成功的试验序号），则 $P(T_r \le m) = P(\text{Bin}(m,p) \ge r), \quad P(T_r > m) = P(\text{Bin}(m,p) \le r-1)$
- 独立几何分布极值：$X\sim\text{Geom}(p) \perp Y\sim\text{Geom}(q) \implies \min(X,Y)\sim\text{Geom}(1-(1-p)(1-q))$；$\max(X,Y)=X+Y-\min(X,Y)$；FS 完全相同
- 信息熵 $H(X)$：
  - $H(X) = -\sum_{x} p(x)\log_2 p(x)$（$0\log_2 0 = 0$）。满足 $0 \le H(X) \le \log_2 |\text{supp}(X)|$（均匀分布取最大）。
  - 严格凹性极值法则：因 $h(x)=-x\log_2 x$ 严格凹（$h''(x)=-\frac{1}{x\ln 2}<0$），在凸线性约束下：最大值在内部驻点（拉格朗日乘子或一阶导 $=0$）取到；最小值在可行多面体的顶点（尽可能多零分量）取到。

## 组合

|      | 有放回             | 无放回              |
| :--- | :----------------- | :------------------ |
| 有序 | $n^k$              | $\frac{n!}{(n-k)!}$ |
| 无序 | $\binom{n+k-1}{k}$ | $\binom{n}{k}$      |

第二类斯特林数 $S(n,k)$ 将 $\{1,\dots,n\}$ 划分为 $k$ 个非空无标号子集。$S(n+1, k) = S(n, k-1) + k\,S(n,k)$，$S(n,k) = \sum_{j=k-1}^{n-1}\binom{n-1}{j}S(j,k-1)$，$S(n, k) = \frac{1}{k!}\sum_{i=0}^k (-1)^{k-i} \binom{k}{i} i^n$

- 并集容斥：$P\!\left(\bigcup_{i=1}^n A_i\right) = \sum_{k=1}^n (-1)^{k-1}\sum_{1\le i_1<\dots<i_k\le n} P(A_{i_1}\cap\dots\cap A_{i_k})$；$P(\text{全错排}) = \sum_{k=0}^n \frac{(-1)^k}{k!} \to e^{-1}$
- $P\!\left(\bigcup_i A_i\right) \le \sum_i P(A_i)$
- $P\!\left(\bigcap_{i=1}^n A_i\right) \ge \sum_{i=1}^n P(A_i) - (n-1)$

- 负二项：$\binom{r + k - 1}{k} = (-1)^k \binom{-r}{k}$，可化简 $\sum_k \binom{k+r-1}{k}p^r q^k = p^r(1-q)^{-r} = 1$。
- 吸收恒等式：
  - $k\binom{n}{k} = n\binom{n-1}{k-1}$
  - $\binom{n}{k}\binom{k}{r} = \binom{n}{r}\binom{n-r}{k-r}$
    - $\text{Bin}$，$\text{E}\left[\binom{X}{r}\right] = \binom{n}{r}p^r$
    - $\text{HGeom}$，$\text{E}\left[\binom{X}{r}\right] = \frac{\binom{w}{r}\binom{n}{r}}{\binom{w+b}{r}}$
  - $\frac{1}{k+1}\binom{n}{k} = \frac{1}{n+1}\binom{n+1}{k+1}$
    - $\text{Bin}$，$\text{E}\left[\frac{1}{X+1}\right] = \frac{1 - (1-p)^{n+1}}{(n+1)p}$
    - 卡特兰数 $C_n = \frac{1}{n+1}\binom{2n}{n}$
- 累加消元：
  - $\sum_{j=0}^k \binom{m}{j}\binom{n}{k-j} = \binom{m+n}{k}$，$\sum_{j=0}^n \binom{n}{j}^2 = \binom{2n}{n}$
  - $\sum_{k=0}^n \binom{a+k}{k}\binom{b+n-k}{n-k} = \binom{a+b+n+1}{n}$
  - $\binom{j}{k} = \binom{j+1}{k+1} - \binom{j}{k+1} \implies \sum_{j=k}^n \binom{j}{k} = \binom{n+1}{k+1}$
- 正交核与二次反演：
  - $\sum_{r=k}^j (-1)^{r-k} \binom{r}{k}\binom{j}{r} = \binom{j}{k}(1 - 1)^{j-k} = \mathbb{I}(j = k)$
  - $P(W = k) = \sum_{r=k}^{\infty} (-1)^{r-k} \binom{r}{k} \text{E}\left[\binom{W}{r}\right]$
  - $f(n) = \sum_{k=0}^n \binom{n}{k} g(k) \iff g(n) = \sum_{k=0}^n (-1)^{n-k}\binom{n}{k} f(k)$

## 级数

1. $\sum_{k=0}^\infty x^k = \frac{1}{1-x}$
2. $\sum_{k=0}^\infty \binom{k+r-1}{r-1} x^k = \frac{1}{(1-x)^r}$
3. $\sum_{k=0}^\infty \frac{x^k}{k!} = e^x$
4. $\sum_{k=0}^\infty \frac{x^{2k}}{(2k)!} = \frac{e^x+e^{-x}}{2} = \cosh x$
5. $\sum_{k=1}^\infty (-1)^{k-1}\frac{x^k}{k} = \ln(1+x)$
6. $\sum_{k=1}^n \frac{1}{k} = \ln n + \gamma + O(n^{-1})$
7. $\sum_{k=1}^\infty \frac{1}{k^2} = \frac{\pi^2}{6}$

## 期望方差

- 基础定理：
  - $\text{Var}(X) = \text{E}\left\{[X - \text{E}[X]]^2\right\} = \sum_{k} [x_k - \text{E}[X]]^2 p_k = \text{E}[X^2] - \text{E}[X]^2$
  - $\text{Cov}(X, Y) = \text{E}\left\{[X - \text{E}[X]][Y - \text{E}[Y]]\right\} = \text{E}[XY] - \text{E}[X]\text{E}[Y]$
  - $\text{E}[aX + b] = a \text{E}[X] + b$
  - $\text{Var}(aX + b) = a^2 \text{Var}(X)$
  - $\text{Var}(X \pm Y) = \text{Var}(X) + \text{Var}(Y) \pm 2\text{Cov}(X, Y)$
- 全期望全方差：
  - $\text{E}[X] = \sum_{i} \text{E}[X \mid A_i] P(A_i)$ 或 $\text{E}[X] = \text{E}\big[\text{E}[X \mid Y]\big]$
  - $\text{Var}(X) = \text{E}\big[\text{Var}(X \mid Y)\big] + \text{Var}\big(\text{E}[X \mid Y]\big)$
  - $\text{Cov}(X, Z) = \text{E}\big[\text{Cov}(X, Z \mid Y)\big] + \text{Cov}\big(\text{E}[X \mid Y], \text{E}[Z \mid Y]\big)$
- 随机项数求和：$X_1, X_2, \dots$ 独立同分布，$N$ 为非负整数值离散随机变量，$N$ 与 $\{X_i\}$ 相互独立。记随机项数和为 $S_N = \sum_{i=1}^{N} X_i$，有
  - $\text{E}[S_N] = \text{E}[N]\text{E}[X_1]$
  - $\text{Var}(S_N) = \text{E}[N]\text{Var}(X_1) + \text{Var}(N)\big(\text{E}[X_1]\big)^2$
- 尾概率求和：
  - $\text{E}[X] = \sum_{k=1}^{\infty} P(X \ge k)$
  - $\text{E}[X^2] = \sum_{k=1}^{\infty} (2k - 1) P(X \ge k)$
  - $\text{Var}(X) = \sum_{k=1}^{\infty} (2k - 1) P(X \ge k) - \left(\sum_{k=1}^{\infty} P(X \ge k)\right)^2$
- 示性函数分解：
  - $\text{E}[X] = \sum_{i=1}^{n} P(A_i)$
  - $\text{Var}(X) = \sum_{i=1}^{n} P(A_i)\big(1 - P(A_i)\big) + 2\sum_{1 \le i \lt j \le n} \big[P(A_i \cap A_j) - P(A_i)P(A_j)\big]$
- PGF 求矩：
  - $\text{E}[X] = G_X'(1^-)$
  - $\text{Var}(X) = G_X''(1^-) + G_X'(1^-) - \big[G_X'(1^-)\big]^2$
