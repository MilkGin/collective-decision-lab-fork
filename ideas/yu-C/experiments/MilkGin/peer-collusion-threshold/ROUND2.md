# yu-C 第二轮记录：从有限枚举到全 q 定理

本轮是在首周结果之后追加的探索性理论工作（非预注册确认性检验）。原始 `PLAN.md` 与首周 `REPORT.md` 保留不变，本文件记录新增结论、复算方式与边界。

## 新增内容

1. **定理 1（E-b-pop 对称二元常数映射，精确半数必诚实胜）**
   - 对所有 \(q=P_{00}+P_{11}\in(1/2,1)\)、所有偶数 \(n\ge4\)，取 \(k=n/2\) 时
     \[
     D_{n,n/2}=\frac{n-2}{4(n-1)}F(q)>0,
     \]
     其中 \(F(q)=q\log(2q)+2(1-q)\log\frac{2(2-q)}{3}-(2-q)\log\frac{2(4+q)}{9}\)。
   - 证明：\(F(1/2)=F'(1/2)=0\)，\(F''(q)=\frac{8(-4q^2+13q+8)}{q(q-2)^2(q+4)^2}>0\) 于 \(0<q<1\)。
   - 这把首周单一的 \(q=17/25,n=8\) 反例推广成无限族；完整推导见 `PROOFS.md` 第 3 节。

2. **E-b-emp 对称二元 flip 的解析证明**
   - 利用 \(Q\) 的 2×2 对称结构与 odds ratio 得到
     \[
     D_{n,k}=\frac{2c(h-k)}{n-1}\log\frac{Q_{00}Q_{11}}{Q_{01}^2},
     \qquad c=(2q-1)/4,
     \]
     以及 odds ratio 的显式平方表达式，从而严格推出
     \[
     \operatorname{sign}D_{n,k}=\operatorname{sign}[(h-k)((h-k)^2-n)].
     \]
   - 首周该公式只有枚举观察，本轮补上手算证明与符号核验；见 `PROOFS.md` 第 4 节。

3. **E-a 自同构置换推论**
   - 对先验的标签自同构双射 \(\sigma\)，有 \(K=I\)，故 \(D=(I-J)(h-k)/(n-1)\)，阈值精确为 \(1/2\)。这统一解释了对称三元先验下换位与 3-cycle 的 E-a 半数阈值。

4. **证书扩充**
   - `certificates/certificates.json` 由 22 条增至 31 条；新增 8 条 E-b-pop 对称常数半数证书（跨 \(q=13/25,5/9,5/8,41/50\) 与 \(n=4,8,12\)）及 1 条 E-a 三元 3-cycle 平手证书。
   - `src/verify_theorems.py` 新增：E-a 恒等式、E-a 对称 flip 闭式、E-b-pop 对称 flip 半数、定理 1 精确恒等式与 \(F''\) 符号、E-b-emp log-odds 恒等式。

## 复算

在 `repo-sync/yu-C` 下：

```powershell
python src\enumerate_all.py
python src\make_certificates.py
python src\verify_certificates.py
python src\verify_theorems.py
python src\summarize_results.py
```

当前结果：
- `verify_certificates.py`：31/31 证书通过；
- `verify_theorems.py`：输出 `OK: all Round-2 symbolic/exact theorem checks passed.`；
- `summarize_results.py`：输出 `All headline claim checks passed.`。

## 仍未完成

- E-b-pop 非对称二元 flip 的全 \(q\) 证明（枚举与数值支持，但未证明）。
- E-b-pop 三元非对称双射的完整分类。
- E-b-emp 一般映射/非对称先验的闭式分类。
- 多 expert、私有先验、随机联盟、序贯观察。
- 任意无 ground truth 互预测机制的一般不可能性上界。
- Lean 4 形式化。