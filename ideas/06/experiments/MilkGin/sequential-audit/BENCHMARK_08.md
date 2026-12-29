# 08 方向完成度基准的逐项量化（2026-12-29；补足后更新）

对照对象：lania02/collective-decision-lab 的 08 方向（yu qiushi / raederhans）`ideas/08/experiments/raederhans/hidden-sources/`，已合并 PR #14（head `48b1c0b`；合并提交 `c23b798`）。
被评对象：06 方向 A 工作包 `ideas/06/experiments/MilkGin/sequential-audit/`（R5–R14，PR #18）。

口径：只量化“按 08 的完成度标准，交付面补齐了多少”；R14 的科学突破性另行判断，不混入完成度权重。权重按 08 对应交付物在评审/复现链中的不可替代性分配，合计 100%。每项按 0–100% 评分，加权求和即总完成度。

版本说明：首轮量化（2026-12-29 投票 V-20261229-02 使用）为 **68.54%**，对应 12 项交付面缺口；按投票结果 B“继续 A 包补齐 08 对齐交付面”补入 PLAN、REVIEW、PAPER.tex/PDF、Overview-zh.pdf、reproduce.py、review_bundle.py、forward.csv 后，同一权重口径复算为 **84.39%**；安装 MiKTeX 25.12 并实际编译 `PAPER.tex` 生成 `PAPER-en.pdf`（0 warnings）后，行 2 由 65% 调至 85%，总分 **87.99%**；R15 展开六个 43 次极小多项式并独立复核后，行 8 由 88% 调至 93%，总分 **88.89%**。各轮使用同一组权重，不追改首轮判据。

## 1. 08 基准交付面

08 目录共 23 个文件：5 份 PDF（`AnonymousPrediction.pdf`、`AnonymousPrediction-TwoColumn.pdf`、`HiddenSources.pdf`、`Overview-zh.pdf`、`Window.pdf`）、3 份 `.tex`（`AnonymousPrediction.tex`、`HiddenSources.tex`、`Window.tex`）、5 份核心文档（`PLAN.md`、`REPORT.md`、`REPRODUCE.md`、`REVIEW.md`、`LITERATURE.md`，另有 `FINITE.md`）、7 组复算/审查脚本（`check.py`、`finite.py`、`bounds.py`、`window.py`、`audit_window.py`、`reproduce.py`、`review_bundle.py`）和 2 份 CSV（`forward.csv`、`window.csv`）。其 `LITERATURE.md:11` 明确把完成度标尺写为：PLAN/REPORT/REPRODUCE/REVIEW/LITERATURE、多份 `.tex`+PDF、脚本与 CSV。

## 2. 06 A 工作包相对 08 的逐项评分（补足后）

| # | 08 基准交付项 | 权重 | 06 A 工作包现状与证据 | 06 得分 | 加权分 |
|---:|---|---:|---|---:|---:|
| 1 | 研究计划/范围冻结（`PLAN.md`） | 5% | 已有 `PLAN.md`：范围/判据/交付/剩余缺口齐全；但写于 R5–R14 之后、非事前注册，故不全给满分 | 85% | 4.25 |
| 2 | 主论文稿（多份 `.tex` + 单/双栏 PDF、摘要/引言/定理证明/附录/图表） | 18% | 已有 `PAPER.md` v7、`PAPER.pdf`（中文主稿打印版）、`PAPER.tex`（英文 LaTeX 稿）、`PAPER-en.pdf`（MiKTeX 25.12 两遍 pdfLaTeX 编译，6 页，0 warnings，`build_tex.py` 可复现）；仍缺 08 式双栏版与图表 | 85% | 15.30 |
| 3 | 补充稿/面向读者材料（第二窗口稿、中文一页图解、`FINITE.md` 等） | 5% | 已有 `CONCLUSION.md`、`Overview-zh.pdf`、各轮 `RESULT.md` 与 `REPORT.md`；无独立图解页与 08 式 FINITE 专稿 | 75% | 3.75 |
| 4 | 结构化报告（`REPORT.md`：字段、假设判据、结果表、边界、交接） | 6% | `REPORT.md` 17 KB+，字段、判据、结果表、失败/边界、08 对齐新增项与交接齐全；R13/R14 已同步 | 95% | 5.70 |
| 5 | 复现说明与一键复算（`REPRODUCE.md`、`reproduce.py` 等） | 6% | 已有 `reproduce.py`，依次跑静态、顺序、V_static 极小多项式、R12 对偶、R12 紧化、R13/R14/R15 六组检查；实测 **6/6 PASS，约 112 s**，空目录包内复验同通过；`REPRODUCE.md` 已补入口 | 95% | 5.70 |
| 6 | 独立复核记录（`REVIEW.md` + 独立审计脚本） | 10% | 已有固定版本 `635d180` 的 `REVIEW.md`：8 个风险方向、6 组命令实测、证书链与 OPEN 项逐条列出；但为仓库内内部复核，非外部同行评审/形式化证明 | 80% | 8.00 |
| 7 | 文献定位与前作边界（`LITERATURE.md` + `forward.csv` 类引文核对） | 6% | `LITERATURE.md` 已更新到 v7（R5–R14），并新增 `forward.csv` 12 条主张→证书/脚本路径映射（含 1 条待核）；仍无系统的外部检索范围记录 | 75% | 4.50 |
| 8 | 核心数学结果闭合（A 包六项目标） | 18% | 见下表 §3 的六项平均 92.5%（严格上下界 100、极小多项式 100、切换边界 85、顺序常数 90、对偶证书 90、驻点解析认证 90） | 93% | 16.74 |
| 9 | 严格证书与复算脚本（08 的 `check/bounds/finite/window/audit` 同类） | 13% | 475 个 `.py`、173 个 `.json`；Fraction 区间/精确多项式证书链、`check_r13.py` **9/9 PASS（64.90 s 实测）**、`expand_minpolys.py` 151 s 重建六极小多项式、`verify_minpolys.py` 6/6 PASS（42 s）、`lab.py verify` 与 `check_submission` 均 PASS | 100% | 13.00 |
| 10 | 可复算数据/证书文件（08 的 CSV/表） | 4% | 165 个 JSON 证书、结果表与 txt 多项式；汇总 CSV 少（仅 1 个 `.csv`），不便于一键对照论文表 | 90% | 3.60 |
| 11 | 独立材料包与哈希（`review_bundle.py`、`SHA256SUMS`、干净目录复算/编译） | 4% | 已有 `review_bundle.py`，生成 `runs/06-review.zip`（**739 文件** + `SHA256SUMS`，约 5.0 MB）；空目录核对 **739/739 SHA 通过** 且 `reproduce.py` 6/6 PASS；bundle 不随仓库提交（脚本可重建） | 90% | 3.60 |
| 12 | 结论边界/失败记录/版本追踪（反例、撤回、未闭合清单、基线 SHA） | 5% | R11 三条错误结论已明确撤回并被反例推翻；未闭合项、失败尝试、基线与每轮目录留痕完整 | 95% | 4.75 |
|  | **合计** | **100%** |  |  | **88.89%** |

结论：按 08 交付面逐项加权，06 A 工作包当前完成度约 **88.9%**（首轮 68.5% → 首次补足 84.4% → TeX 编译 88.0% → R15 极小多项式展开 88.9%；等权原始分平均 88.2%）。
分解看：核心数学结果 + 严格证书 + 数据 + 诚实边界四项（行 8/9/10/12，权重 40%）得分 **95.2%**；08 对齐交付面八项（行 1–7、11，权重 60%）得分 **84.7%**（首轮 52.3%，首次补足 78.7%）。剩余差距集中在：双栏版/图表、外部独立评审与切换边界等核心数学剩余缺口；不再是缺文件、`.tex` 未编译或 43 次极小多项式未展开级别。

## 3. A 包六项核心数学结果细分

| A 包目标（`REPORT.md:7`） | 完成度 | 依据/剩余缺口 |
|---|---:|---|
| 严格上下界 | 100% | `static/certify_static.py`、`seq/certify_seq.py`：V_static/V_seq 双侧证书与严格 gap；R5–R12 切换区间证书 |
| 极小多项式 | 100% | V_static 9 次极小多项式显式给出并 mod 7/19 证不可约；V_seq(2) 六坐标均 43 次且在 `K=Q(t*)` 闭合；R15 已将 `m_V,m_xA,m_s,m_m,m_n,m_lam` 全部展开为本原整系数多项式，精确消失且 mod 163 不可约（`verify_minpolys.py` 6/6 PASS） |
| 参数切换边界 | 85% | 平台 `[3/2,1+h*]`、`κ*=1+h_q`、静态 ψ 窗口精确 `[1+h*,5/3]` 已证；一般 κ 的 `κ_entry/κ_switch` 仅数值括号、混合段活动集符号分解未做 |
| 顺序常数 | 90% | κ≥2 顺序常数双侧证书；3 参族固定有理策略 sup 认证；参数空间 `(mA,nB,w)` 未做区间认证 |
| 对偶证书 | 90% | 18 个有理中心 + R12 连续段 `[1.70,2.00]`（48 中心）已证；闭合段内 `L<cψ`，未追上 ψ |
| 驻点解析认证 | 90% | `stat_cert`/`stat_cert3`：Krawczyk 存在唯一性 + Hessian 负定 + `[0,1]^3` 运行时全局根隔离；立方体外负根未隔离、参数空间未认证 |
| **平均** | **92.5%（计 93%）** | 行 8 的评分依据 |

## 4. 敏感性

- 若只按核心数学/证书（行 8/9/10/12）看，完成度约 **95%**；按 08 交付面全 12 项看，R15 后 **88.9%**。
- 距离 08 全项仍差：单/双栏多版式与图表、独立外部评审/形式化证明、`forward.csv` 式系统引文核对，以及 §3 中切换边界等核心数学剩余缺口。
- 数据来源均为本仓库本地文件；未使用浮点推测替代证书，本表只是交付面打分，不改变 `PAPER.md` 中任何数学结论的真值状态。

喵