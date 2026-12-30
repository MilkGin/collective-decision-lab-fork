# yu-C（本地草稿）：Qiu–Carroll–Allen mutual-predictability 打分下的合谋阈值——n≤8 精确枚举、闭式与反例

第二轮补稿见 [PROOFS.md](PROOFS.md) 与 [ROUND2.md](ROUND2.md)：新增 E-b-pop 对称二元常数映射全 q 半数定理、E-b-emp flip 解析证明与 9 条新证书（总计 31 条）。

| 字段 | 本次记录 |
|---|---|
| 方向、提交账号、实验短名 | 方向 `yu-C`（按用户指定命名）；账号 `MilkGin`；短名 `peer-collusion-threshold` |
| 类型和进度 | 理论 + 精确枚举 + 反例；首周本地交付 + 第二轮全 q 定理补稿完成，已纳入分支 `yu-C/MilkGin/peer-collusion-threshold`，尚未开 PR |
| 关联任务 | 用户 2026-12-30 指令“那就做 C”；来源为 `yu-survey/research_notes/智能体方向数学选题调研/agent_economics_evaluation.md:44-50` 的候选 C1 |
| 基线版本 | `upstream/main` `86d819e81ddbcbfcab5793015e4dcbbd41249710`；分支 `yu-C/MilkGin/peer-collusion-threshold`（首周草稿曾在 `repo-sync/cdl-06` HEAD `08ca0ce080c2a468e3641f4dc8721530d78ea4c8` 上整理，未修改该工作树） |
| builds_on | Qiu–Carroll–Allen, arXiv:2601.20299（ICLR 2026，mutual-predictability 打分与 Appendix B 合谋实验）；Schoenebeck–Yu 2023（共享先验下诚实 BNE）；Han–Schoenebeck–Tao–Xia, arXiv:2502.00260（相邻的 peer prediction 合谋阈值，见第 7 节区别） |
| 工具与分工 | 本地 Python 3.12 + SymPy 仅用于整数素因数分解；精确符号判定全部用自写 `Fraction` 对数区间界；无 LLM 人工判断、无外部 API 参与计算 |

## 1. 假设与判据

### 1.1 冻结模型

- \(n\) 个参与者，真实信号 \(X=(X_1,\dots,X_n)\in\mathcal A^n\) 服从可交换分布；打分只依赖二元边际
  \[
  P_{ab}=\Pr(X_i=a,X_j=b)\quad(i\neq j),\qquad P_{ab}=P_{ba},\quad p_a=\sum_bP_{ab}.
  \]
  本文的枚举先验全部由可交换潜变量模型生成，因而对每个 \(n\le 8\) 都是真正可扩展的 \(n\) 人可交换先验，不只是任意两两矩阵。
- 单个诚实 expert；对报告对 \((r_s,r_t)\) 的分数采用 Qiu–Carroll–Allen 的 log scoring：
  \[
  s_Q(r_s,r_t)=\log Q(r_t\mid r_s)-\log Q(r_t)
  =\log\frac{Q_{r_sr_t}}{q_{r_s}q_{r_t}} .
  \]
  参与者 \(i\) 的期望分数为对所有 \(t\neq i\) 的 target 平均（除以 \(n-1\)）。
- 联盟 \(C\) 有 \(k\) 人，诚实者 \(h=n-k\) 人，\(\alpha=k/n\)；诚实者报告恒等映射 \(\mathrm{id}\)，联盟成员共享同一确定性映射 \(\sigma:\mathcal A\to\mathcal A\)。
- 三种 expert 口径（前两种为主，第三种用于检验“实际报告总体”的有限总体含义）：
  1. **E-a（真实先验校准）**：\(Q=P\)，固定不随联盟比例改变。
  2. **E-b-pop（报告总体校准，总体/有放回口径）**：令
     \[
     Q_\alpha=(1-\alpha)^2P_{HH}+\alpha(1-\alpha)(P_{HC}+P_{CH})+\alpha^2P_{CC},
     \]
     其中 \(P_{XY}\) 是两两实际报告分布（按映射 pushforward）；这正是“expert 用报告总体按类型比例混合后的两两联合分布重新校准”的总体版本。
  3. **E-b-emp（有限总体经验口径）**：expert 用当前 \(n\) 人全部有序异人对的经验分布
     \[
     \widehat Q_{n,k}=\frac{h(h-1)P_{HH}+hk(P_{HC}+P_{CH})+k(k-1)P_{CC}}{n(n-1)} .
     \]
- 判据：\(D_{n,k}=U_H-U_C\)，其中 \(U_H\) 是一个诚实 source 对其余 \(n-1\) 人的平均期望分数，\(U_C\) 是联盟 source 的平均期望分数。\(D>0\) 诚实严格占优，\(D=0\) 平手，\(D<0\) 联盟占优。E-a 下阈值 \(k^*\) 是 \(D_{n,k}=0\) 的实数根，\(\alpha^*=k^*/n\)；若 \(D>0\) 对所有 \(k=1,\dots,n-1\) 成立，记为“无翻转”。

### 1.2 可推翻条件

- 任何表中符号若与精确对数区间证书不符即推翻对应结论。
- 猜想“E-b-pop 下对称二元 \(\alpha^*=1/2\)”若在 \(n\le 8\) 的某一有理先验/非恒等映射上出现半数处严格非零，即被推翻；本次已找到常数映射反例。
- 猜想“E-a 下 \(\alpha^*>1/2\) 不可能”若找到精确有理反例即推翻；本次已找到偏斜先验 + 常数映射反例。
- 所有结论仅针对上述单一 expert、共享先验、共享确定性映射模型；不覆盖多 expert、私有先验、随机联盟策略。

## 2. 方法与复算

工作目录：`ideas/yu-C/experiments/MilkGin/peer-collusion-threshold`（分支 `yu-C/MilkGin/peer-collusion-threshold`；本地草稿副本在 `repo-sync/yu-C`）。

```powershell
cd repo-sync/yu-C
python src/enumerate_all.py        # 生成 tables/binary_enumeration.csv, tables/ternary_enumeration.csv, tables/summary.json
python src/make_certificates.py    # 生成 certificates/certificates.json（31 条）
python src/verify_certificates.py  # 独立复验精确对数线性形式 + 有理区间符号
python src/verify_theorems.py      # 第二轮全 q 恒等式与符号证明核验
python src/summarize_results.py    # 对 CSV 断言核心定理/反例模式并打印摘要
```

- 精确算术：`src/peerexact.py` 把每个分数/差写成 \(\sum_p c_p\log p\)（\(c_p\in\mathbb Q\)，\(p\) 为素数）。判定符号时对每个 \(\log p\) 用恒等式
  \(\log p = e\log2+\log m\)（\(m\in[1,2)\)）与 \(\operatorname{atanh}\) 级数
  \(\log m=2\sum_{j\ge0}\frac{y^{2j+1}}{2j+1}\)，\(y=(m-1)/(m+1)\in[0,1/3]\)，加显式几何余项界，全部用 `Fraction` 做区间运算；默认 24 项，必要时加倍直到区间排除 0。证书中保存的区间宽度约 \(10^{-25}\) 到 \(10^{-24}\)。
- 浮点数只用于 CSV 的辅助展示列与报告中的近似说明，不参与任何符号/阈值判定。
- 先验：二元 9 个可交换潜变量先验（5 个对称 + 4 个非对称）；三元 4 个（3 个对称 + 1 个非对称）。对称先验对每个字母标签对称且边际均匀；非对称先验用于检验“均匀边际/标签对称”是否必要。具体矩阵与边际见 `tables/summary.json` 及 `PLAN.md`。
- 枚举范围：二元全部 3 个非恒等映射；三元全部 26 个非恒等映射（按函数图共轭分类：6 个置换、18 个 rank-2、3 个常数）；\(n=2,\dots,8\)；每个 \((n,\sigma)\) 在三种专家的 \(k=1,\dots,n-1\) 上全枚举。共 567 个二元行、2184 个三元行。

## 3. 结果与证明

### 3.1 固定先验 expert（E-a）的一般恒等式

对任意可交换二元边际 \(P\) 与确定性映射 \(\sigma\)，定义
\[
I=\sum_{a,b}P_{ab}\log\frac{P_{ab}}{p_ap_b},\quad
J=\sum_{a,b}P_{ab}\log\frac{P_{a,\sigma(b)}}{p_a p_{\sigma(b)}},\quad
K=\sum_{a,b}P_{ab}\log\frac{P_{\sigma(a),\sigma(b)}}{p_{\sigma(a)}p_{\sigma(b)}}.
\]
令 \(A=I-J,\ B=K-J\)。直接按 source 类型与 target 类型计数可得
\[
U_H=\frac{(h-1)I+kJ}{n-1},\qquad
U_C=\frac{hJ+(k-1)K}{n-1},
\]
从而
\[
\boxed{D_{n,k}=U_H-U_C=\frac{(h-1)A-(k-1)B}{n-1}
=\frac{(n-k-1)A-(k-1)B}{n-1}.}
\]
因此：

1. \(A=I-J\ge0\)（严格正除非退化；这是共享先验下诚实为 BNE 的单偏离条件，亦是 Qiu–Carroll–Allen Theorem 1 在单 expert 情形的直接推论）。
2. 若 \(A>0\)：
   - \(B\le0\)：\(D_{n,k}>0\) 对所有 \(k=1,\dots,n-1\) 成立（无翻转）。
   - \(B>0\)：\(D\) 关于 \(k\) 严格递减并在
     \[
     \boxed{k^*=1+(n-2)\frac{A}{A+B}
     =1+(n-2)\frac{I-J}{I+K-2J}\in(1,n-1)}
     \]
     处分母为零；\(k<k^*\) 诚实严格占优，\(k>k^*\) 联盟严格占优；\(k^*=n/2\) 时 \(\alpha^*=1/2\)。
3. 与 \(1/2\) 的精确比较（\(n>2\)）：
   \[
   k^*\gtrless \frac n2 \iff B\lessgtr A \iff K\lessgtr I.
   \]
   即 \(K>I\Rightarrow\alpha^*<1/2\)，\(K=I\Rightarrow\alpha^*=1/2\)，\(J<K<I\Rightarrow\alpha^*>1/2\)；\(K\le J\) 时无翻转。
4. \(n=2\) 时任意 \(\sigma\) 均有 \(D_{2,1}=0\)（两人互为唯一 target，诚实/联盟 source 都只面对一个异类 target），故表中标为 `trivial_n2_tie`。

枚举结果与公式一致：二元 E-a 的 189 行全部符号单调；三元 E-a 的 728 行也全部符号单调；E-b-pop 同样全部单调；E-b-emp 出现大量非单调（见 3.4）。

### 3.2 闭式定理 I：标签对称先验 + 常数映射（E-a）

设字母表大小 \(A\in\{2,3\}\)，先验标签对称且边际均匀：\(P_{aa}=d\)，\(P_{ab}=o\)（\(a\neq b\)），\(d+(A-1)o=1/A\)，\(d>o\)（正相关）。取常数映射 \(\sigma(x)\equiv c\)。可手算：
\[
I=Ad\log(A^2d)+A(A-1)o\log(A^2o),
\]
\[
J=\frac1A\log(A^2d)+\frac{A-1}{A}\log(A^2o),\qquad
K=\log(A^2d).
\]
于是
\[
A_{\text{diff}}:=I-J=\left(Ad-\frac1A\right)\log\frac do,\qquad
B_{\text{diff}}:=K-J=\frac{A-1}{A}\log\frac do,
\]
\[
\boxed{k^*=1+(n-2)\frac{A^2d-1}{A^2d+A-2}}\qquad(A^2d>1).
\]
- 二元对称情形 \(A=2\)，写 \(q=2d\in(1/2,1)\)，得到
  \[
  k^*=1+(n-2)\frac{2q-1}{2q},\qquad
  \lim_{n\to\infty}\frac{k^*}{n}=\frac{2q-1}{2q}.
  \]
  当 \(q\downarrow1/2\) 时 \(k^*\downarrow1\)，最小获胜整数联盟恒为 \(k=2\)，阈值比例 \(\alpha^*\approx(1+(n-2)(2q-1)/(2q))/n\to 1/n\)；因此 E-a 下不存在与信息结构无关的正常数容忍比例。例如 \(q=17/25\)（由对称潜变量 \(r=4/5\) 生成）时 \(k^*=1+\frac{6\cdot(34/25-1)}{34/25}=1+\frac{6\cdot9}{34}=\frac{44}{17}\approx2.588\)，故 \(n=8\) 时 \(k=2\) 诚实胜、\(k=3\) 联盟胜（证书 `binary_const_a_n8_k2_honest`/`...k3_coalition` 精确式为 \(\frac{2}{35}\log\frac{17}{8}>0\) 与 \(\frac{1}{25}\log\frac{8}{17}<0\)）。
- 三元对称 \(A=3\) 时 \(k^*=1+(n-2)(9d-1)/(9d+1)\)；因 \(d<1/3\)（非完全相关），\(9d<3\)，故 \((9d-1)/(9d+1)<1/2\)，阈值严格小于 \(1/2\)；完全相关极限 \(d\to1/3\) 才到 \(1/2\)。枚举与之一致（三元无任何 E-a \(>1/2\) 行）。

### 3.3 定理 II：对称二元 flip 映射的精确阈值

设二元对称（位翻转不变）先验 \(P=\begin{pmatrix}d&o\\o&d\end{pmatrix}\)，\(d>o\)，\(q=2d\in(1/2,1)\)，取翻转型欺骗 \(\sigma(x)=1-x\)。

**E-a：** \(P\) 在同时翻转两坐标下不变，故 \(K=I\)；直接计算
\[
I=q\log(2q)+(1-q)\log(2(1-q)),\quad
J=q\log(2(1-q))+(1-q)\log(2q),
\]
\[
A=I-J=(2q-1)\log\frac{q}{1-q}=B>0,
\qquad
D_{n,k}=\frac{(2q-1)\log\frac{q}{1-q}}{n-1}(n-2k)=\frac{A(h-k)}{n-1}.
\]
所以 \(n\) 奇时 \(k<(n/2)\) 诚实胜、\(k>(n/2)\) 联盟胜；\(n\) 偶时 \(k=n/2\) 精确平手（证书 `binary_flip_a_n8_k4_tie` 的对数线性形式为空）。

**E-b-pop：** 令翻转后的非对角矩阵
\(P_{\rm off}=\begin{pmatrix}o&d\\d&o\end{pmatrix}\)。对任意 \(n,k\) 与 \(\alpha=k/n\)，实际有序对分布是
\(HH\) 与 \(CC\) 均为 \(P\)，\(HC\) 与 \(CH\) 均为 \(P_{\rm off}\)；总体报告精确度为
\[
Q_\alpha=(1-\alpha)^2P+\alpha^2P+\alpha(1-\alpha)(P_{\rm off}+P_{\rm off})
=wP+(1-w)P_{\rm off},\quad w=\alpha^2+(1-\alpha)^2\ge\frac12,
\]
等号仅在 \(\alpha=1/2\)。记 \(s_P(Q)\) 为实际分布 \(P\) 在 expert \(Q\) 下的分数、\(s_{\rm off}(Q)\) 为 \(P_{\rm off}\) 的分数。因 \(P,P_{\rm off}\) 边际均为 \((1/2,1/2)\)，二者分数差为
\[
s_P(Q)-s_{\rm off}(Q)=2(d-o)\log\frac{C}{D}\ge0,
\]
其中 \(C,Q\) 对角元、\(D\) 非对角元，\(C-D=(2w-1)(d-o)\)。又诚实 source 的 target 中 \(h-1\) 个诚实、\(k\) 个联盟，联盟 source 中 \(h\) 个诚实、\(k-1\) 个联盟，故
\[
D_{n,k}=\frac{h-k}{n-1}\big(s_P(Q)-s_{\rm off}(Q)\big).
\]
于是 \(k<n/2\) 时 \(D>0\)，\(k>n/2\) 时 \(D<0\)，\(n\) 偶且 \(k=n/2\) 时 \(h=k\) 强制 \(D=0\)：**E-b-pop 下对称二元 flip 的 \(\alpha^*=1/2\) 精确成立**（证书 `binary_flip_bpop_n8_k3_honest`/`k4_tie`/`k5_coalition`）。枚举还显示：对本文全部 9 个二元先验（包括 4 个非对称先验）和 \(n\le8\)，flip 在 E-b-pop 下都给出严格半数阈值；是否对任意非对称二元可交换先验恒真尚待证明。

**三元标签对称的置换映射：** 对 3 个对称三元先验、\(n=3,\dots,8\)、全部 5 个非恒等置换（3 个换位 + 2 个 3-cycle），E-a 与 E-b-pop 的符号串都精确为“\(k<n/2\) 正、\(k=n/2\) 零、\(k>n/2\) 负”（证书含 `ternary_perm3cycle_bpop_n8_k4_tie`）。非对称三元先验下该结论不普遍成立（例如 n=8 的某些 3-cycle 在 E-b-pop 下半数处严格为正），说明标签对称假设必要。

### 3.4 反例与有限总体现象（E-b-emp 及猜想修正）

#### 反例 1：E-b-pop 下“对称二元 \(\alpha^*=1/2\)”对任意映射为假

取对称二元先验 `b_sym_r4/5`（\(P_{00}=P_{11}=17/50,\ P_{01}=P_{10}=4/25\)，配对一致率 \(q=2d=17/25\)），\(n=8\)，常数映射 \(\sigma\equiv0\)：

| 模型 | k=1..7 符号串（+诚实胜，0平，-联盟胜） | 含义 |
|---|---|---|
| E-a | `++-----` | 阈值在 (2/8,3/8)，小于 1/2 |
| E-b-pop | `+++++--` | k=5（α=5/8）仍诚实胜；k=6（α=3/4）联盟胜；阈值在 (5/8,3/4) **严格大于 1/2** |
| E-b-emp | `+++++-+` | 非单调：k=6 联盟胜而 k=7 诚实又胜 |

E-b-pop 的精确证书：k=4 半数处 \(D=\frac{24}{175}\log11-\frac{99}{350}\log13+\frac{51}{350}\log17>0\)（`binary_const_bpop_n8_k4_honest`），k=5 处仍正，k=6 处 \(D=\frac37\log7+\frac{17}{350}\log17+\frac{58}{175}\log83-\frac{19}{50}\log617<0\)（`binary_const_bpop_n8_k6_coalition`）。因此原猜想必须限定映射子类：**flip/双射可以有 \(\alpha^*=1/2\)，但常数共识型欺骗在 E-b-pop 下反而更难在低比例下得逞，阈值可大于 1/2**。三元对称 \(r=3/4\) 常数映射更极端：E-b-pop 下 n=8 符号串 `++++++-`（k≤6 诚实胜、k=7 联盟胜，阈值在 (3/4,7/8)），证书 `ternary_const_bpop_n8_k6_honest`/`k7_coalition`；E-a 下同一先验为 `++-----`（阈值 <1/2）。

#### 反例 2：E-a 下阈值可严格大于 1/2

取非对称二元先验 `b_asym_pi1/20_r19/20`（\(Z\sim\mathrm{Bern}(1/20)\)，每位参与者以 \(19/20\) 报告 \(Z\)，否则翻转；边际 \(p_1=19/200\)），\(\sigma\equiv0\)，\(n=8\)：
- E-a 符号串 `++++---`：\(k=4\)（α=1/2）诚实严格胜，\(k=5\)（α=5/8）联盟胜。
- 精确证书：\(D_{8,4}=-\frac{513}{2800}\log7-\frac{57}{2800}\log19+\frac{57}{700}\log181>0\)；\(D_{8,5}=-\frac{57}{280}\log7-\frac{19}{1400}\log19+\frac{57}{700}\log181<0\)。
- 这证明 E-a 阈值无需“弱 expert”就已能高于 1/2；机制是偏斜先验下常数多数答案的“共识坍缩”策略，且该结论只对特定非标签对称先验成立（本文全部三元 E-a 行均 \(\le1/2\)）。

#### 有限总体现象：E-b-emp 的 flip 有精确非单调公式

仍取对称二元先验 \(P=\begin{pmatrix}d&o\\o&d\end{pmatrix}\)（\(d>o\)），\(\sigma=\mathrm{flip}\)。有序对分布使得 \(HH\) 与 \(CC\) 实际分布均为 \(P\)，\(HC/CH\) 均为 \(P_{\rm off}\)，但有限总体经验权重为
\[
w_{\rm emp}=\frac{h(h-1)+k(k-1)}{n(n-1)},\qquad
w_{\rm emp}-\frac12=\frac{(h-k)^2-n}{2n(n-1)}.
\]
因此
\[
\boxed{\operatorname{sign}D_{n,k}=\operatorname{sign}\big[(h-k)((h-k)^2-n)\big]}
\]
（\(d>o\) 保证乘性正因子 \(2(d-o)/(n-1)>0\)）。这解释了所有对称二元先验在 E-b-emp 下 flip 的同一符号串：
- \(n=8\)：k=1..7 为 `++-0+--`（k=3，α=3/8 联盟胜；k=4 平；k=5，α=5/8 诚实又胜；k=6 联盟再胜）；证书 k3 精确式 \(\frac{18}{175}\log11+\frac{18}{175}\log31-\frac{18}{175}\log359<0\)，k5 为其相反数。
- 额外平手条件 \((h-k)^2=n\)：例如 \(n=4\) 时三个 k 全平手（`000`）；\(n=9\) 时 k=3,6 也平手。
- 这是“expert 用排除了自身的有限总体有序异人对经验分布”产生的自指伪影，而不是大总体报告校准的单调阈值；正文将 E-b-pop 与 E-b-emp 分开报告正是为了避免把这个伪影当成总体机制性质。

### 3.5 枚举表概览

- 二元表 `tables/binary_enumeration.csv`：9 先验 × 7 个 n × 3 映射 × 3 模型 = 567 行。
- 三元表 `tables/ternary_enumeration.csv`：4 先验 × 7 个 n × 26 映射 × 3 模型 = 2184 行。
- 单调行统计（符号忽略 0 后全为 + 后 -）：
  - 二元 E-a 189/189、E-b-pop 189/189、E-b-emp 50/189；
  - 三元 E-a 728/728、E-b-pop 728/728、E-b-emp 518/728。
  - E-b-emp 共有 139 个二元行、210 个三元行出现“先负后正”的再进入现象。
- 三元对称 \(r=3/4,n=8\) 各类映射代表符号串（全部映射落在同一类内得到同一串，已逐映射核对）：

| 三元映射类（映射数） | E-a | E-b-pop | E-b-emp |
|---|---|---|---|
| 换位 `perm_transposition`（3） | `+++0---` | `+++0---` | `++-0+--` |
| 3-cycle（2） | `+++0---` | `+++0---` | `+++0---` |
| rank2 chain3（6） | `+++----` | `++++---` | `++++---` |
| rank2 two fixed + tail（6） | `++-----` | `+++++--` | `+++++-+` |
| rank2 2-cycle + tail（6） | `+++----` | `++++---` | `+++++--` |
| 常数（3） | `++-----` | `++++++-` | `+++++++` |

其中 rank2 在 E-a/E-b-pop 下普遍使阈值低于 1/2，常数在 E-b-pop 下使阈值高于 1/2；3-cycle 在 E-b-emp 下不出现换位/二元 flip 的有限总体振荡，说明有限总体伪影依赖映射的轨道结构。

## 4. 证书与独立复验

`certificates/certificates.json` 含 31 条证书（首周 22 条 + 第二轮 9 条），每条包含：
- 精确有理先验矩阵、模型、n、k、映射；
- 精确对数线性形式（素数 log 的有理系数）；
- 24 项有理区间上下界（完整大整数分数串）与符号；
- 浮点近似仅作可读参考。

`python src/verify_certificates.py` 做两步独立检查：(i) 只用存下的素数系数和区间界验证区间严格不含 0；(ii) 从先验/映射/模型重新推导并逐项比对精确对数线性形式完全一致。当前输出：`OK: verified 31 certificates (exact log-linear forms + rational interval signs).`
`python src/verify_theorems.py` 额外验证第二轮恒等式与符号结论，当前输出：`OK: all Round-2 symbolic/exact theorem checks passed.`

## 5. 失败尝试与边界

- 最初把“E-b-pop 报告总体校准”和“E-b-emp 有限总体异人对经验分布”混为一个“kind b”，导致 n=8 时 flip 在 k=3 已联盟胜、k=5 又诚实胜等看似矛盾的结果；拆分两种口径后得到精确解释：E-b-pop 是单调半数阈值，E-b-emp 有精确符号公式 \(sign[(h-k)((h-k)^2-n)]\)。这是本轮最重要的建模修正。
- 没有采用浮点搜索得到的“K<I / 阈值 >1/2”随机不可行两两矩阵作为证据；随机生成的两两矩阵未必能扩展为 \(n\) 人可交换先验。最终所有报告先验都用潜变量模型保证对每个 \(n\le8\) 可扩展。
- 未做/不能推出：
  - “任意无 ground truth、只用报告互预测的机制”的普遍不可能性上界未证明；本文只给出本机制族内 E-a 常数映射阈值可任意小（弱相关时）的现象，不能外推为任意机制定理。
  - 多 expert、私有先验、随机联盟策略、序贯通信/共享观察未覆盖。
  - E-b-pop 下非对称二元 flip 是否恒半数阈值仍是枚举观察（9 先验 × n≤8）与随机数值检验，未给全 q 证明；对称二元常数映射的“半数处严格诚实胜”已由第二轮定理 1 对所有 q、偶数 n 证明（见 `PROOFS.md` 第 3 节）。
  - 对称二元 flip 的 E-b-emp 非单调公式已在第二轮用 odds ratio 给出完整手算证明（`PROOFS.md` 第 4 节）；一般映射/非对称先验仍未完成。
  - Lean 4 形式化尚未做（依赖 `yu-C` 落仓/checker 白名单确认）。
- 仓库落地约束：分支 `yu-C/MilkGin/peer-collusion-threshold` 已创建并承载本目录；但 `tools/check_submission.py` 的 `EXPERIMENT` 正则仍只接受方向编号 `01`–`14`，因此 `python -m tools.check_submission --base upstream/main` 会在路径白名单处报错，需维护者放宽 checker 或另做编号映射后才适合开 PR。本次未修改 checker，也未改动 `repo-sync/cdl-06` 的脏工作树。

## 6. 文献查新与新颖性定位（重要修订）

本轮补查发现相邻理论工作比初版调研时更近，因此不能声称“首次给出 peer prediction 合谋阈值”：

1. **Qiu, Carroll, Allen, arXiv:2601.20299（ICLR 2026）**：目标机制来源；Theorem 1 共享先验诚实 BNE；Appendix B 只有实验观察（欺骗者过半即倾向欺骗，但 expert 换成 SmolLM-360M 时多数欺骗者仍可被识别），明确把 collusion/Byzantine 留作 future work。本轮是在其 Algorithm 1 log scoring 上做单 expert 精确阈值。
2. **Han, Schoenebeck, Tao, Xia, arXiv:2502.00260 / WWW'25 (DOI 10.1145/3696410.3714585)**：直接相邻。该文提出 ex-ante Bayesian \(k\)-strong equilibrium 与 Bayesian \(k\)-strong equilibrium，并给出二元 peer prediction、任意严格 proper scoring rule、联盟成员全部固定报 \(h\) 或 \(\ell\)（常数偏离）时的 \(k_E,k_B\) 阈值公式。区别：(i) 本文严格使用 Qiu 的“\(\log Q(r_t\mid r_s)-\log Q(r_t)\)”含先验基线项，阈值会因基线项不同而改变；(ii) 本文枚举**任意确定性映射 \(\sigma\)**（含 flip、rank-2、3-cycle、常数），并给出 E-a 的一般 \(I,J,K\) 闭式；(iii) 本文加入 expert 按报告总体重校准的 E-b-pop / E-b-emp 三口径与精确有理证书。若只保留 E-a + 常数映射，本文公式可视为该文阈值思想在 QCA 打分下的特例/平移，必须引用该文。
3. **Zhao, Chen, Zhou, arXiv:2406.01794（CTF-PP）**：确有 Byzantine-robust peer prediction 与 weak-SCP collusion 界（Theorem 5.10 / 6.11：\(|M_*|+|C_*|\le \frac{\delta}{2K}(n-1)\) 下 0-IA + weak-SCP），并明确 strong-SCP（共享信念的强合谋）留作未来工作。其机制要求 compact scoring matrix、结论是 weak-SCP 而非 QCA 的精确 \(\alpha^*\) 阈值；需在正式 report 中引用并声明机制/稳健性概念不同。
4. **Song et al., arXiv:2610.35888（MARBLE 2026）**：连续高斯报告/CRPS 的 manipulation-resistant oracle；结论在 non-colluding reporters 的均衡路径上成立，不是离散 QCA log scoring 的联盟比例阈值。
5. **经典 peer prediction**（Schoenebeck–Yu 2023、Frongillo–Witkowski、Radanovic 等）提供诚实 BNE/几何刻画；本轮未重开全文，正式投稿前需按 Gaps 清单逐篇核对是否已有任意映射阈值。

## 7. 交接

- 下一步最有价值：在分支上继续补 E-b-pop 非对称二元 flip 的全 q 证明，并按 `PROOFS.md` 第 6 节处理三元非对称双射与多 expert 扩展；Lean 4/纯数学证明稿可优先从第二轮定理 1 与 E-b-emp 公式开始。
- PR 前置：请维护者确认 `yu-C` 非数字方向编号的 checker 白名单（或映射到数字槽）；PR 模板中的基线 SHA 用 `86d819e81ddbcbfcab5793015e4dcbbd41249710`。
- 复核者优先查：`certificates/certificates.json` 的 22 条是否可独立复算；`tables/summary.json` 的单调统计；3.1 的 \(D_{n,k}\) 计数公式是否与代码 `payoff_diff_expr` 的 target 数一致；3.3 E-b-pop 的 \(D=(h-k)(s_P-s_{\rm off})/(n-1)\) 推导。
- 需要维护者另行更新：`yu-C` 编号与 `tools/check_submission.py` 白名单；仓库 README/方向总表中的 `yu-C` 条目；PR 模板中的基线 SHA 与依赖。

## 8. 第二轮补充（2026-12-30）

完整推导见 `PROOFS.md`，变更记录见 `ROUND2.md`。核心新增：

1. **定理 1（E-b-pop 对称二元常数映射，全 q）**：任意 \(q=P_{00}+P_{11}\in(1/2,1)\) 与偶数 \(n\ge4\)，在精确半数 \(k=n/2\) 有
   \[
   D_{n,n/2}=\frac{n-2}{4(n-1)}\left[q\log(2q)+2(1-q)\log\frac{2(2-q)}{3}-(2-q)\log\frac{2(4+q)}{9}\right]>0,
   \]
   因括号内函数在 \(q=1/2\) 处值和一阶导均为 0、二阶导在 \((0,1)\) 恒正。这把首周 \(q=17/25,n=8\) 的单一反例扩展为无限族。
2. **E-b-emp 对称二元 flip 公式已完整证明**：用 \(Q\) 的 odds ratio 得到
   \[
   \operatorname{sign}D_{n,k}=\operatorname{sign}[(h-k)((h-k)^2-n)],
   \]
   不再依赖枚举观察。
3. **E-a 标签自同构双射推论**：若 \(\sigma\) 为先验自同构，则 \(K=I\)，阈值精确为 \(1/2\)。
4. **证书与验证**：证书由 22 条增至 31 条；`src/verify_theorems.py` 新增对上述恒等式与符号结论的精确/符号核验。