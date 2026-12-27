# 从工具的输出到准确率

计分单元遵循每篇原文。没有将重复出现的测试用例拼成一个新测试集。正式实验以原作者标签为真值，定义有数据竞争为正类 P，无竞争为负类 N。每一项预测为 race、safe 或 unknown。后者包含显式未决、预处理失败、不支持、运行错误和资源超限。将未决按真值分成 U+、U−。

|列名|百分比的分子与分母|
|---|---|
|accuracy|全测试集准确率 (TP + TN) / (P + N)，未决在分母中|
|decided_accuracy|传统二分类准确率 (TP + TN) / (TP + TN + FP + FN)，限明确判定|
|coverage|判定覆盖率 (TP + TN + FP + FN) / (P + N)|
|precision|TP / (TP + FP)|
|recall|TP / P，其中 P = TP + FN + U+|
|f1|2TP / (2TP + FP + FN + U+)|
|decided_recall, decided_f1|限明确结果的召回率和 F1，分别使用 TP / (TP + FN) 和 2TP / (2TP + FP + FN)|
|fpr, negative_hit_rate|FP / N 与 TN / N，N = TN + FP + U−|

未决没有作为负类预测。百分数四舍五入到两位，分母为零记 NA。全量准确率等于覆盖率与已判定准确率之积（用未舍入的小数）。比较文件中的百分数差值为百分点。原文计数和发布的标签总数见 configs。论文都未直接报告这里全部换算后的百分数。

## OOPSLA

六对修复来自表 3 和镜像 datasets/commits.txt。pre-commit 是已知缺陷，post-commit 是修复版本。对每个版本汇总全部告警。出现 CIDI 的报错记 T-R，仅有其他类型告警记 P-R，均视为告警，全部内核均 DRF 记 D。原文表 3 的 FAIL 表示结果与版本预期冲突。按原文实验要求，修复前产生告警且修复后无告警才算整对成功。另列 P-R 作为未决的敏感性分析。

表 1 的 CAV’14 与表 4 的分类清单没有独立而完整的二元真值，另存复现计数。表 2 记录带确证告警的内核。表 4 保留作者输出每一行，包括相同文件内同名内核的重复行。原驱动 cav14-run.py 将 GNU time %e 的秒数除以 1024 后写入 JSON。extract 步骤乘回 1024，保留原始秒和最大常驻集 KiB 的单位。第三方基线可能出现在作者表格的静态列，不进入本仓库汇总。

## TACAS

用原始竞赛网页中第一列工具的 1,029 个任务标识核对 YAML。原始结果中 1 项后来作废，任务名为 pthread-ext/37_stack_lock_p0_vs_concur，保留为论文分母的一部分。所有任务按 no-data-race.prp 的 expected_verdict 标注，true 表示安全，false 表示竞争。运行包只传源文件及任务标识。组合调用遵守原版包装器。单策略使用同一预处理函数和 run_racer_once，只取对应的分析模式。单策略输出按工具的 may/must 判据独立解释。

退出码非零时优先作为无法判定。对退出码为零的输出，按 BenchExec 顺序识别 imprecise、must、may、No data races found，分别得到未决、竞争、未决、安全。原论文表 1 有 68 个确认的正确竞争结论和 30 个未获见证确认的正确竞争结论，按真值比较时相加。没有重新运行任何外部见证验证器，也没有重算竞赛分数。paired.csv 的 either 是任一单策略与组合判定不同的任务标志，按三值输出比较，不将两个不同错误码视为两个类别。

## APLAS

[作者扩展版](https://arxiv.org/abs/2609.00246)附录 G.1–G.2 给出了两种属性和三值结论。no-data-race 的正类为存在竞争，unreach-call 的正类为错误函数可达，均对应 YAML 的 expected_verdict 为 false。TRUE 是负类预测，FALSE 是正类预测，UNKNOWN 和错误保留为未决。表 5 的 47 项预期为 false，Goblint 全部为 UNKNOWN。表 6 的 43 项预期为 true，Goblint 全为 TRUE。二者按属性拆开比较，因此两类错误为零并不足以推出 100% 验证准确率。

对 63 项 no-data-race 另列告警分类。进程正常退出且原始日志明确包含 [Warning][Race] Memory location 才计阳性。无此警告且判定为 true 才计阴性，其余未决。原文没有报告这一告警准确率。可达性只统计验证结论。core.csv 为计时输入，单次墙钟时间包含进程启动，按每个程序自身基础配置求变化率再算术平均。时限 300 秒，失败保留状态，不将超时当作完成时间。

## 核对边界

- comparison.csv 中的 published 由论文的混淆计数及标注总数重算。无定义项为 NA。百分数差按显示的两位数计算。results/goblint/tables3_5_6.csv 和 results/faial/table4.csv 保留按组对照。
- 组合模式与竞赛逐项比对时归一化为 safe、race、unknown。错误码另外保留。三种模式共享 1,011 项同判，差异为下近似 11、上近似 10、交集 3、并集 18。原文未给出计算 11 的逐项清单。
- 日志哈希对应实际运行，可用于本地核查。同一工具再次执行时，运行时间、临时文件名和输出顺序可能变化。跨平台优先比对程序校验值、标签以及判定，不要求两个时刻的日志逐字节相同。
