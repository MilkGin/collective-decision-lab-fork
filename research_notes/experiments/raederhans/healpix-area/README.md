# HEALPix 的四角近似会损失多少面积

**对全部整数分辨率 $N\ge2$，最坏的八个像元都紧贴极点。** 把四个角依次用短大圆弧连接，它们的面积低估会随 $N$ 增加，极限约为 9.96837%。全网平均绝对相对偏差同时趋于零。真实的 HEALPix 曲边像元始终等面积。

[英文论文 PDF](paper/healpix-area.pdf) · [LaTeX 源码](paper/healpix-area.tex) · [英文复算附录](paper/SUPPLEMENT.md) · [中文研究报告](REPORT.md) · [证明](PROOF.md) · [前作与代码对照](SOURCES.md) · [第二轮复核和新定理](review/REPORT.md)

## 结果怎样使用

设单位球上的真面积为 $A=\pi/(3N^2)$，四角大圆多边形面积为 $G$。取每格误差 $e=G/A-1$。例如 $N=256$ 时共有 786,432 格，最大绝对相对偏差约 9.96812%，平均绝对相对偏差约 0.000947%。只检查全网带符号误差的平均值会得到零，局部高估与低估正好抵消。

| 想核对的结论 | 英文论文 | 证据 |
|---|---|---|
| 哪些格子最坏，具体偏多少 | 定理 1，第 2、3 节 | 一致不等式和 11 个可手算小例。$N=1$ 单独处理 |
| 第二名何时换位，何时恰好 16 格超过 1% | 定理 2，第 4 节 | 两个门槛为 22 和 24。大分辨率统一证明，[有限整数证书](verify.py) 核对其余情形 |
| 平均绝对偏差为什么含对数项 | 定理 4，第 5 节 | 推出前两项和 $O(N^{-3})$ 余项 |
| 均方根与其他绝对矩 | 定理 7，第 6 节 | 给出全部正阶的渐近常数，以及[数值界](review/constants.py) |

由 [Astro-CS-Database 的 D2 推导](https://github.com/fujiaze/Astro-CS-Database/blob/217e56d99dab32041d1ecbab0564042d1883dfd3/%E5%AE%9E%E9%AA%8C/healpix-polar/docs/DERIVATIONS-P3.md#L48-L72) 可知，触极格的极限和一部分超限计数早有记录。本题从单格极限出发，目标是排除其他任意像元，尤其是环号随分辨率增长的竞争者，并刻画误差在整个球面上的分布。未经过外部同行评议。

## 本地复算

在本目录运行前两条命令即可复核有限分类并查看重点数值。第三条显示网格均值的收敛过程。这三项只需要 Python 标准库。

~~~sh
python -I -B verify.py
python -I -B area.py --sweep 1 2 3 4 21 22 23 24 32 256
python -I -B review/moments.py
~~~

装有 python-flint 0.9.0 时还可运行 [turns.py](review/turns.py) 和 [constants.py](review/constants.py)，复算独立外角积分和两项常数区间。可选 [crosscheck.py](crosscheck.py) 使用 Astropy 的四角接口。详细环境、命令、结果和重建英文稿的方法见[复算附录](paper/SUPPLEMENT.md)。
