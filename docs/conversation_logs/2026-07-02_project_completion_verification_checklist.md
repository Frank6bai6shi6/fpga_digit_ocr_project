# 项目完成总览与验证清单

记录日期：2026-07-02

## 1. 当前项目总体状态

当前项目已经完成了一个从 Python 视觉算法验证到 FPGA RTL 综合的轻量数字 OCR 原型系统。

总体链路为：

```text
七段数字图像生成
-> 灰度化
-> 二值化
-> 3x3 二值多数滤波
-> 扫描线特征提取
-> LUT 数字分类
-> RTL 顶层综合
```

当前完成度判断：

- Python 规则视觉算法：已完成基础链路、增强数据、批量评估、错误分析。
- 视觉鲁棒性优化：已完成扫描线自动搜索和 3x3 多数滤波验证。
- RTL 链路：已接入 `majority3x3`，并完成 Vivado 综合。
- 待补充：Vivado 仿真截图、实现阶段资源/时序报告、真实图像数据、ML/CNN 对比模型。

## 2. 阶段完成清单

| 阶段 | 已完成内容 | 完成度验证方法 | 目标文件/报告 |
|---|---|---|---|
| 1. 合成数字图像 | 生成 0-9 七段数码管 PGM 图像 | 运行 `python python_tools\generate_digits.py`，检查是否生成 10 张图像 | `data/synthetic_images/digit_0.pgm` 到 `digit_9.pgm` |
| 2. Python 基础识别链路 | 完成灰度化、二值化、扫描线跳变统计、左右偏置特征 | 运行 `python python_tools\scanline_feature_test.py`，检查输出 10 个五维特征向量 | `python_tools/scanline_feature_test.py`，`data/digit_scanline_features.csv` |
| 3. LUT 分类器生成 | 将五维特征映射到 0-9，解决 2/3/5 冲突 | 运行 `python python_tools\lut_generate.py`，确认输出 `Collisions: none` | `python_tools/lut_generate.py`，`data/scanline_lut.py`，`rtl/digit_lut.v` |
| 4. 基础 RTL 模块 | 完成灰度化、二值化、扫描线特征、LUT 分类、顶层链路 | 在 Vivado 中运行相关 testbench 或综合 `top` | `rtl/grayscale.v`，`rtl/binarize.v`，`rtl/scanline_feature.v`，`rtl/digit_lut.v`，`rtl/top.v` |
| 5. LED 自测链路 | 不依赖摄像头，循环输入特征并用 LED 显示识别结果 | 在 Vivado 中仿真 `tb_led_selftest_top` 或上板观察 LED 0-9 循环 | `rtl/led_selftest_top.v`，`rtl/led_selftest_board_top.v`，`tb/tb_led_selftest_top.v` |
| 6. 增强数据集 | 生成平移、亮度变化、噪声、遮挡等扰动样本 | 运行 `python python_tools\augment_digits.py`，检查 `data/augmented_images` 下是否有 100 张 PGM | `python_tools/augment_digits.py`，`data/augmented_images/` |
| 7. 阈值鲁棒性测试 | 评估不同二值化阈值下的识别表现 | 运行 `python python_tools\threshold_test.py`，查看最佳阈值和准确率 | `python_tools/threshold_test.py`，`data/threshold_eval.csv` |
| 8. 扫描线自动搜索 | 自动搜索更优的上水平线、下水平线、中垂线位置 | 运行 `python python_tools\scanline_optimize.py`，查看最佳候选 | `python_tools/scanline_optimize.py`，`data/scanline_search.csv` |
| 9. 批量识别评估 | 输出预测明细、分组准确率、混淆矩阵、错误样本 | 运行 `python python_tools\evaluate_scanline.py`，查看 summary/confusion/errors | `python_tools/evaluate_scanline.py`，`data/scanline_eval_*_summary.csv` |
| 10. 3x3 多数滤波 Python 验证 | 在二值图上加入去噪，提升噪声样本鲁棒性 | 运行带 `--denoise` 的评估命令，查看准确率是否达到当前增强集 100% | `data/scanline_eval_optimized_denoise_summary.csv` |
| 11. 3x3 多数滤波 RTL | 将 Python 验证有效的多数滤波转换为 Verilog 模块 | 在 Vivado 中仿真 `tb_majority3x3`，检查孤立噪点是否被滤除、密集区域是否保留 | `rtl/majority3x3.v`，`tb/tb_majority3x3.v` |
| 12. RTL 顶层升级 | 将顶层更新为 `binarize -> majority3x3 -> scanline_feature`，并使用优化扫描线位置 | 综合 `top`，检查是否无 error、无 critical warning | `rtl/top.v`，`project_1/project_1.runs/synth_1/runme.log` |
| 13. Vivado 综合报告 | 已完成一次综合并生成资源报告 | 查看 `top_utilization_synth.rpt` 和 Vivado Reports 面板 | `project_1/project_1.runs/synth_1/top_utilization_synth.rpt` |
| 14. 项目日志记录 | 新建对话日志文件夹并记录阶段进展 | 检查 `docs/conversation_logs` 下是否有日志 md | `docs/conversation_logs/2026-07-02_progress_log.md`，本文件 |

## 3. 关键实验结果

### 3.1 视觉算法鲁棒性结果

| 方法 | 扫描线参数 | 去噪 | 准确率 | Invalid |
|---|---|---:|---:|---:|
| 默认扫描线 LUT | upper=80, lower=180, middle=80 | 否 | 76.00% | 23 |
| 自动搜索扫描线 LUT | upper=55, lower=165, middle=70 | 否 | 81.00% | 19 |
| 自动搜索扫描线 LUT + 3x3 多数滤波 | upper=55, lower=165, middle=70 | 是 | 100.00% | 0 |

验证文件：

- `data/scanline_eval_default_summary.csv`
- `data/scanline_eval_optimized_summary.csv`
- `data/scanline_eval_optimized_denoise_summary.csv`
- `data/scanline_eval_optimized_denoise_confusion.csv`

### 3.2 当前 Vivado 综合结果

综合报告路径：

```text
project_1/project_1.runs/synth_1/top_utilization_synth.rpt
```

综合时间：

```text
Thu Jul 2 16:30:42 2026
```

目标器件：

```text
xc7z010clg400-1
```

资源使用情况：

| 指标 | Used | Available | Utilization |
|---|---:|---:|---:|
| Slice LUTs | 598 | 17600 | 3.40% |
| Slice Registers | 412 | 35200 | 1.17% |
| Block RAM Tile | 0 | 60 | 0.00% |
| DSPs | 0 | 80 | 0.00% |
| Bonded IOB | 35 | 100 | 35.00% |
| BUFGCTRL | 1 | 32 | 3.13% |

综合日志结论：

```text
Synthesis finished with 0 errors, 0 critical warnings and 1 warnings.
synth_design completed successfully
```

模块资源观察：

```text
top                  : 1112 cells
u_majority3x3        : 916 cells
u_scanline_feature   : 160 cells
```

说明：

- 当前 3x3 多数滤波主要消耗 LUT 和寄存器。
- 未使用 BRAM 和 DSP，说明该视觉预处理模块仍然非常轻量，适合 FPGA 边缘部署。

## 4. 每一步的建议验证标准

### 4.1 Python 算法阶段

验证目标：

- 所有脚本能正常运行。
- 输出 CSV 文件存在。
- clean 数据 0-9 全部正确。
- augmented 数据有明确准确率、错误样本和混淆矩阵。

建议命令：

```powershell
python python_tools\generate_digits.py
python python_tools\scanline_feature_test.py
python python_tools\lut_generate.py
python python_tools\augment_digits.py
python python_tools\threshold_test.py
python python_tools\scanline_optimize.py
python python_tools\evaluate_scanline.py --output-prefix data\scanline_eval_default
python python_tools\evaluate_scanline.py --upper-y 55 --lower-y 165 --middle-x 70 --output-prefix data\scanline_eval_optimized
python python_tools\evaluate_scanline.py --upper-y 55 --lower-y 165 --middle-x 70 --denoise --output-prefix data\scanline_eval_optimized_denoise
```

通过标准：

- `lut_generate.py` 输出无冲突。
- `scanline_eval_optimized_denoise_summary.csv` 中 `all` 行准确率为 `1.0000`。
- `scanline_eval_optimized_denoise_confusion.csv` 对角线均为 10，其余预测为 0。

### 4.2 RTL 模块阶段

验证目标：

- 独立模块能仿真。
- 顶层链路能仿真。
- 综合无 error、无 critical warning。

建议在 Vivado 中依次验证：

1. 设置仿真顶层为 `tb_majority3x3`。
2. Run Behavioral Simulation。
3. 期望 Tcl Console 输出：

```text
tb_majority3x3 PASS
```

4. 设置仿真顶层为 `tb_top`。
5. Run Behavioral Simulation。
6. 期望 Tcl Console 输出：

```text
tb_top PASS
```

目标文件：

- `tb/tb_majority3x3.v`
- `tb/tb_top.v`
- `rtl/majority3x3.v`
- `rtl/top.v`

### 4.3 综合阶段

验证目标：

- `synth_design completed successfully`
- `0 errors`
- `0 critical warnings`
- 资源报告存在。

重点查看：

```text
project_1/project_1.runs/synth_1/runme.log
project_1/project_1.runs/synth_1/top_utilization_synth.rpt
```

当前已经满足：

- 综合完成。
- `top.dcp` 已生成。
- `top_utilization_synth.rpt` 已生成。
- 当前资源数据已记录在本文件第 3.2 节。

### 4.4 实现阶段

当前状态：

- 旧的 `impl_1` 报告存在，但时间早于本次 `majority3x3` 综合。
- 因此它不能代表加入滤波后的最终实现结果。

下一步验证方法：

1. 在 Vivado 中运行 Implementation。
2. 查看：

```text
project_1/project_1.runs/impl_1/top_utilization_placed.rpt
project_1/project_1.runs/impl_1/top_timing_summary_routed.rpt
project_1/project_1.runs/impl_1/top_power_routed.rpt
```

通过标准：

- route 完成。
- timing summary 中 WNS 不为负，或者至少记录负值用于后续优化。
- power report 能正常生成。

## 5. 当前仍未完成的内容

| 内容 | 当前状态 | 下一步 |
|---|---|---|
| Vivado behavioral simulation | 尚未记录 PASS 截图/日志 | 跑 `tb_majority3x3` 和 `tb_top` |
| Implementation 后资源/时序 | 本次滤波版本尚未重新实现 | 运行 implementation |
| ROI 自动检测 | `rtl/roi_detect.v` 为空 | 后续补自动 ROI |
| 真实图像数据集 | 尚未建立 | 拍摄或采集真实数码管图像 |
| 传统 ML 模型 | 尚未加入 | 增加决策树/SVM/MLP |
| Tiny CNN | 尚未加入 | 后续进入深度学习视觉算法阶段 |
| 量化模型部署 | 尚未加入 | 先完成 ML/CNN baseline 后再做 |

## 6. 下一步建议

最推荐下一步：

```text
Vivado 仿真验证 -> Implementation -> 资源/时序报告归档
```

具体执行顺序：

1. 跑 `tb_majority3x3`。
2. 跑 `tb_top`。
3. 保存 Tcl Console PASS 截图或日志。
4. 运行 Implementation。
5. 记录 placed utilization、routed timing、power。
6. 将结果追加到本日志或新建下一份日志。

下一份日志建议命名：

```text
docs/conversation_logs/2026-07-02_vivado_sim_impl_results.md
```
