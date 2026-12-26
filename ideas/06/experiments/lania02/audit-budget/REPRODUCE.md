# 复算模型选择的标注预算

从仓库根目录运行。实测 Python 3.12.14，依赖见 [requirements.txt](requirements.txt)。脚本只在本地计算，不调用模型或在线 API。以下命令把结果写入独立临时目录。

## 无需答卷的检查

```bash
work=ideas/06/experiments/lania02/audit-budget
out=$(mktemp -d)
python -m pip install -r "$work/requirements.txt"
python -B "$work/test_audit_budget.py" -v
python -B "$work/figure.py" --out "$out/audit.pdf"
```

[合成测试](test_audit_budget.py) 枚举 1 至 7 个样本的所有可行分歧数、胜数和正整数预算，按位置穷举无放回子集，对照五条策略的选型概率。在另一组不等长留出簇中直接逐题计分，交叉检查折叠计算和权重。若剩余分歧数低于最大预算，程序应报错。插图从 [baselines.csv](baselines.csv) 和 [audit_budget.csv](audit_budget.csv) 读取等任务权结果，可与 [原图](paper/audit.pdf) 对照。

## 有授权输入时的全量复算

先按[仓库恢复说明](../../../../../docs/data.md)恢复本地输入，或按[归档来源](../../../../../study/extra06/README.md)重建。沿用上方的工作目录变量。若表格在另一位置，给第一条命令加上 `--inputs` 和四个 CSV 所在目录。

```bash
python -B "$work/audit_budget.py" --out "$out"
cmp "$work/baselines.csv" "$out/baselines.csv"
cmp "$work/audit_budget.csv" "$out/audit_budget.csv"
python -B "$work/figure.py" --tables "$out" --out "$out/audit.pdf"
```

脚本先对照 [SHA-256 清单](../../../../../docs/inputs.sha256)，检查 study/extra06 下的 WG.csv、items.csv、ARC_norm.csv、HS_norm.csv。复算不输出任一模型的逐题预测、真值或题号。跨平台如遇末位浮点差异，可对百分数及百分点列使用 0.000001 的绝对容差，分类和整数列应一致。

## 如何读两张表

- `baselines.csv` 每行是一种历史排序。主分析 equal_task 对 ARC-Challenge 和 HellaSwag 各自的归一评分准确率等权平均。ARC 与 HS 各只用一个任务重排，检验对历史证据的依赖。各组排序均无平手。history_wins、history_ties、history_losses 指旧选择在整个 WinoGrande 上与另一模型比较的胜、平、负对数。
- `coin_pct` 是成对随机选择的期望准确率。keep_pct 是保留旧选择的准确率。hindsight_pct 是已知全部目标答案后，每对始终使用一个较强模型的描述性参照。headroom_pp 为后两者之差。conflicts_pct 和 shared_errors_pct 分母都是全部配对与题目的组合数。
- `audit_budget.csv` 覆盖三种历史、八个预算和五条规则。random 从全部可用题中抽，conflict 仅从分歧题中抽。coin 在两者审计得分相同时抛公平硬币，keep_tie 在相同时保留旧选择。两条冷启动规则的准确率与历史无关，表中按历史重复是为了计算相应的换模比例。
- `conflict_conservative` 仅在候选的分歧胜数严格超过同预算下公平二项分布的 95% 分位数时切换。conservative_wins_required 给出所需最小胜数，若它大于预算则始终保留原选择。这是探索性对照，未校准线上误切换概率。
- `mean_accuracy_pct` 是期望留出准确率，choose_historical_challenger_pct 是选择历史排名较低者的期望比例。vs_keep_pp 相对保留该行历史选择，以百分点计。改善或变差的模型对计数忽略绝对值不超过十亿分之一个百分点的计算差。
- `drop_one_min_vs_keep_pp` 与 `drop_one_max_vs_keep_pp` 是每次去掉一个模型及其 19 对、在剩下 171 对上重新等权平均后的最小与最大差值。20 次结果共享大量模型和题目，只描述对模型池构成的敏感性，不能作置信区间。

## 计算口径

对每对模型单独处理。将 1,267 道 WinoGrande 题按选项对哈希分成 821 簇，每次留一整簇作测试。其余题中有 N 道，D 道分歧，其中 W 道由候选答对。随机抽 b 道的分歧数 K 服从 Hypergeom(N,D,b)，只审分歧时 K 恒为 b。给定 K，候选在分歧中答对的题数服从 Hypergeom(D,W,K)。二元选项下，每道分歧恰有一方答对。这些概率均对无放回抽样分布直接求和，使用浮点运算，无随机种子。

每折以选择概率对两模型在留出簇上的正确题数加权，再汇总除以 1,267，最后等权平均 190 对。折内相同的计数可以合并并保留重数。各模型对、折与预算共用数据，同一标签数量也可能有不同的筛选与复核成本。结果只适用于这份固定预测档案及所列策略。外部数据复用条件见[原始记录](../../../../../study/extra06/README.md#引用与再分发边界)。

## 解析结论的小例检查

从仓库根目录运行下面的标准库脚本，不需要答卷。

~~~sh
python -I -B ideas/06/experiments/lania02/audit-budget/check_minimax.py
~~~

脚本依次枚举 L 从 0 到 4、所有可用核验预算和可行的十分位差距与分歧率，逐条求两种假设下可见记录的概率。共 540 组有理数比较。对 f=0.6 的两标签特例，网格最大为 33/400，连续极值用导数零点的有理区间单独包围。有限核对不能代替稿件的一般下界证明。

## Manuscript build

Run these commands from the experiment directory with TeX Live, pdfLaTeX and the supplied vector figure. The bibliography is inline.

~~~sh
cd paper
build=$(mktemp -d)
cp main.tex audit.pdf "$build/"
cd "$build"
for pass in 1 2 3; do
    pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex || exit 1
done
~~~

The preprint source archive needs only main.tex and audit.pdf at its root. The compiled manuscript is for review. Supply approved names and affiliations in the AuthorLine macro before posting. Check the contribution credits, references, AI statement and data terms with all authors.
