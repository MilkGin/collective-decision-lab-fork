# yu-C 第二轮：定理与证明补稿（AI 自检版）

本文件补充第二轮的全 \(q\) 闭式结论与证明；数值验证仍由 `src/verify_theorems.py` 做精确有理数/符号核验。这里的“证明”是手算推导加程序符号核验，不等同于外部同行评审或 Lean 4 形式化。

## 0. 记号

对可交换二元边际
\[
P=\begin{pmatrix}d&o\\o&e\end{pmatrix},\qquad d+e+2o=1,
\]
记边际 \(p_0=d+o,\ p_1=e+o\)，协方差参数 \(c=d-p_0^2=e-p_1^2=o-p_0p_1\)。正相关对应 \(c>0\)。二元对称先验可写成
\[
P=\begin{pmatrix}q/2&(1-q)/2\\(1-q)/2&q/2\end{pmatrix},\qquad q=P_{00}+P_{11}\in(1/2,1),
\]
此时 \(c=(2q-1)/4\)。

E-a、E-b-pop、E-b-emp 的 \(D_{n,k}=U_H-U_C\) 定义同 `REPORT.md`。所有 \(D\) 已按 target 数除以 \(n-1\)。

## 1. E-a 一般恒等式（复核）

令
\[
I=\sum_{a,b}P_{ab}\log\frac{P_{ab}}{p_ap_b},\quad
J=\sum_{a,b}P_{ab}\log\frac{P_{a,\sigma(b)}}{p_ap_{\sigma(b)}},\quad
K=\sum_{a,b}P_{ab}\log\frac{P_{\sigma(a),\sigma(b)}}{p_{\sigma(a)}p_{\sigma(b)}}.
\]
按 source 类型和目标类型计数：
\[
U_H=\frac{(h-1)I+kJ}{n-1},\qquad
U_C=\frac{hJ+(k-1)K}{n-1},
\]
故
\[
D_{n,k}=\frac{(h-1)(I-J)-(k-1)(K-J)}{n-1}. \tag{1}
\]
记 \(A=I-J,\ B=K-J\)。若 \(A>0,B>0\)，阈值
\[
k^*=1+(n-2)\frac{A}{A+B}.
\]
若 \(B\le0\)，则 \(D>0\) 对所有 \(1\le k<n\) 成立；\(n=2\) 时恒为平手。\(n>2\) 时
\[
k^*\gtrless n/2\iff K\lessgtr I. \tag{2}
\]

## 2. 对称二元 flip：E-a 与 E-b-pop 的精确半数阈值（复核并补全）

### 2.1 E-a

对称 \(P\) 下，位翻转 \(\sigma(x)=1-x\) 满足
\[
K=I,\qquad I-J=(2q-1)\log\frac{q}{1-q}.
\]
代入 (1) 得
\[
D_{n,k}=\frac{(2q-1)\log(q/(1-q))}{n-1}(h-k). \tag{3}
\]

### 2.2 E-b-pop

设联盟比例 \(\alpha=k/n\)、\(\beta=1-\alpha\)。在 E-b-pop 下，报告总体为
\[
Q_\alpha=(1-\alpha)^2P_{HH}+\alpha(1-\alpha)(P_{HC}+P_{CH})+\alpha^2P_{CC}.
\]
对对称二元 flip，\(P_{HH}=P_{CC}=P\)，且混合对的期望两两报告矩阵等于“一个报告来自 \(P\)、另一个来自翻转后的 \(P_{\mathrm{off}}\)”的混合。记 \(w=\alpha^2+(1-\alpha)^2\)，可写成
\[
Q_\alpha=wP+(1-w)P_{\mathrm{off}},\qquad
P_{\mathrm{off}}=\begin{pmatrix}(1-q)/2&q/2\\q/2&(1-q)/2\end{pmatrix}.
\]
其对角元
\[
A_Q=\frac14+\frac{2q-1}{4}(1-2\alpha)^2,\qquad
B_Q=\frac14-\frac{2q-1}{4}(1-2\alpha)^2,
\]
故当且仅当 \(\alpha=1/2\) 时 \(Q_\alpha\) 为均匀矩阵、所有报告对的得分均为零。

令 \(s_P(Q)\)、\(s_{\mathrm{off}}(Q)\) 分别为实际对齐分布 \(P\) 与翻转分布 \(P_{\mathrm{off}}\) 在 expert \(Q\) 下的平均得分。由 source/target 类型计数，
\[
D_{n,k}=\frac{h-k}{n-1}\big(s_P(Q_\alpha)-s_{\mathrm{off}}(Q_\alpha)\big). \tag{4}
\]
直接代入 \(P-P_{\mathrm{off}}\) 只有对角/非对角差：
\[
s_P(Q_\alpha)-s_{\mathrm{off}}(Q_\alpha)
= (2q-1)\log\frac{A_Q}{B_Q}\ge0,
\]
等号仅在 \(\alpha=1/2\)。因此 \(D_{n,k}\) 与 \(h-k\) 同号，E-b-pop 对称二元 flip 的阈值精确为 \(\alpha^*=1/2\)。

> 注：非对称二元先验下 E-b-pop flip 的半数阈值在 9 个先验、\(n\le8\) 枚举及随机数值检验中均成立，但尚未给出全 \(q\) 证明；见第 6 节开放项。

## 3. 新定理：E-b-pop 对称二元常数映射在精确半数处必为诚实胜

**定理 1（半数处恒诚实胜）。** 设二元先验对称、配对一致率 \(q\in(1/2,1)\)，映射为常数 \(\sigma\equiv0\)（或 \(\sigma\equiv1\)）。对任意偶数 \(n=2m\ge4\)，取 \(k=m\)（联盟比例恰为 \(1/2\)），则
\[
D_{n,n/2}=\frac{n-2}{4(n-1)}F(q)>0, \tag{5}
\]
其中
\[
F(q)=q\log(2q)+2(1-q)\log\frac{2(2-q)}{3}-(2-q)\log\frac{2(4+q)}{9}. \tag{6}
\]
因此常数映射在 E-b-pop 下、任意 \(q>1/2\) 与任意偶数 \(n\ge4\) 的精确半数处都不是联盟胜；阈值严格大于 \(1/2\)。

**证明。** 令 \(\alpha=1/2\)，即 \(h=k=m=n/2\)。常数映射 \(\sigma\equiv0\) 使联盟报告恒为 0。直接计算 E-b-pop 报告总体：
\[
Q=\begin{pmatrix}(4+q)/8&(2-q)/8\\(2-q)/8&q/8\end{pmatrix},
\qquad q_0=\frac34,\quad q_1=\frac14.
\]
故三个对数比值为
\[
L_{00}=\log\frac{2(4+q)}{9},\qquad
L_{01}=L_{10}=\log\frac{2(2-q)}{3},\qquad
L_{11}=\log(2q).
\]
将 \(h=k=m\) 代入 \(D\) 的 source/target 计数：
\[
D_{n,n/2}
=\frac{m-1}{2(n-1)}
\left[qL_{11}+2(1-q)L_{01}-(2-q)L_{00}\right]
=\frac{n-2}{4(n-1)}F(q).
\]
再证 \(F(q)>0\) 于 \(q\in(1/2,1)\)。直接求导：
\[
F(1/2)=0,\qquad F'(1/2)=0,
\]
\[
F''(q)=\frac{8(-4q^2+13q+8)}{q(q-2)^2(q+4)^2}.
\]
在 \(0<q<1\) 上，\(-4q^2+13q+8\ge 8>0\)（端点 \(q=1\) 为 17），分母为正，故 \(F''(q)>0\)。于是 \(F\) 在 \([1/2,1)\) 严格凸且 \(F(1/2)=F'(1/2)=0\)，从而 \(F(q)>0\) 对 \(q>1/2\) 成立。证毕。

**推论。** 原先在 `REPORT.md` 中列出的 \(q=17/25,n=8,k=4\) 反例被推广为无限族：任意弱相关 \(q\downarrow1/2\)、任意 \(n=4,6,8,\dots\) 都在精确半数处出现诚实严格胜。这说明 E-b-pop 下“对称二元阈值恒为 \(1/2\)”不仅对常数映射失败，而且失败不是单个参数巧合。

> 边界：本定理只断言偶数 \(n\) 的精确半数点；奇数 \(n\) 没有 \(k=n/2\) 整数格点，不在此定理声称范围内。

## 4. 新证明：E-b-emp 对称二元 flip 的精确非单调公式

对对称二元先验和 flip 映射，有限总体经验 expert 的报告矩阵 \(Q\) 仍为对称矩阵，边际为 \((1/2,1/2)\)。记 \(h=n-k,\ d=h-k,\ c=(2q-1)/4\)。直接代入 E-b-emp 的定义可得
\[
D_{n,k}=\frac{2c(h-k)}{n-1}\log\frac{Q_{00}Q_{11}}{Q_{01}^2}. \tag{7}
\]
进一步把 \(Q\) 的条目代入并令 \(n=h+k,\ d=h-k\)，有
\[
\frac{Q_{00}Q_{11}}{Q_{01}^2}
=\left(
\frac{(2q-1)(d^2-n)+n(n-1)}
     {(2q-1)(d^2-n)-n(n-1)}
\right)^2. \tag{8}
\]
记括号内分子为 \(N_+=T+n(n-1)\)、分母为 \(N_-=T-n(n-1)\)，其中 \(T=(2q-1)(d^2-n)\)。则
\[
N_+-N_-=2n(n-1)>0,\qquad N_++N_-=2(2q-1)(d^2-n).
\]
因 \(q>1/2\)，比值平方大于 1 当且仅当 \(|N_+|>|N_-|\)，等价于 \((N_+-N_-)(N_++N_-)>0\)，即 \(d^2-n>0\)。结合 (7) 得
\[
\operatorname{sign}D_{n,k}
=\operatorname{sign}\big[(h-k)((h-k)^2-n)\big]. \tag{9}
\]
这给出了 `REPORT.md` 中式 (9) 的完整手算证明（此前为枚举观察）。

## 5. E-a 的映射自同构推论

若 \(\sigma\) 是先验 \(P\) 的标签自同构（\(P_{\sigma(a),\sigma(b)}=P_{ab}\) 且 \(p_{\sigma(a)}=p_a\)），则 (1) 中
\[
K=\sum_{a,b}P_{ab}\log\frac{P_{\sigma(a),\sigma(b)}}{p_{\sigma(a)}p_{\sigma(b)}}
=\sum_{a,b}P_{ab}\log\frac{P_{ab}}{p_ap_b}=I.
\]
于是 \(A=B=I-J\)，若 \(A>0\)，则
\[
D_{n,k}=\frac{A(h-k)}{n-1},
\]
阈值精确为 \(\alpha^*=1/2\)。这解释了对称三元先验下所有置换（换位与 3-cycle）在 E-a 下的半数阈值，并说明非对称三元先验下 3-cycle 的 E-b-pop 失败不违背该 E-a 结论。

## 6. 仍未解决的问题（明确不作为定理）

1. **E-b-pop 非对称二元 flip 的全 \(q\) 证明**：9 个二元先验、\(n\le8\) 枚举全为半数，随机有理/浮点检验未找到反例，但尚缺解析证明。
2. **E-b-pop 非对称三元双射**：报告已给出枚举反例（n=8 的部分 3-cycle 在半数处严格为正），完整分类未做。
3. **E-b-emp 一般映射与非对称先验**：目前只有对称二元 flip 的完整公式；常数映射与三元映射的非单调规律仍为枚举观察。
4. **多 expert、随机联盟策略、私有先验、序贯观察**：均未覆盖。
5. **一般无 ground truth 机制的不可能性上界**：未证明。
6. **Lean 4 形式化**：未做；当前以精确有理证书 + SymPy 符号恒等式 + 手算证明为主。

## 7. 复算入口

在 `repo-sync/yu-C` 下运行：
```powershell
python src\enumerate_all.py
python src\make_certificates.py
python src\verify_certificates.py
python src\verify_theorems.py
python src\summarize_results.py
```
`verify_theorems.py` 检查第 1–4 节的恒等式与符号结论（包括 (1)、(3)、(4)、(5)、(7)、(8) 的精确 LogLin 等式和 \(F''\) 的 SymPy 化简）。