# FPGA 七段数字 OCR

这是我的2025-2026年度大学生创新训练计划的项目，欢迎大家的使用，评价和纠错。项目初步阶段是一个面向 FPGA 的轻量级、可解释七段数字识别原型。项目使用扫描线特征和查找表（LUT）识别 0–9 数字，提供从 Python 算法验证、数据增强和鲁棒性评估，到 Verilog RTL 实现与 Vivado 综合的完整流程。

> 当前项目属于 FPGA 友好的规则视觉 OCR，而不是深度学习 OCR。文中的 `100%` 准确率来自项目内 100 张合成增强图像，不代表真实摄像头场景中的最终性能。

## 项目特点

- 自动生成 0–9 七段数码管灰度图像
- 使用三条扫描线统计黑白跳变次数
- 引入扫描线左右偏置特征，消除数字 2、3、5 的 LUT 冲突
- 自动搜索更优扫描线位置
- 使用 FPGA 友好的 3×3 二值多数滤波抑制椒盐噪声
- 输出预测明细、分类汇总、混淆矩阵和错误样本
- 提供完整 Verilog RTL 流水线及多个 Testbench
- 已完成 Xilinx Zynq-7000 器件上的 Vivado 综合验证

## 系统架构

```text
像素流输入
   │
   ▼
灰度化 grayscale
   │
   ▼
阈值二值化 binarize
   │
   ▼
3×3 多数滤波 majority3x3
   │
   ▼
扫描线特征提取 scanline_feature
   │
   ▼
数字查找表 digit_lut
   │
   ▼
digit[3:0] + digit_valid
```

最终使用的五维特征为：

```text
(
  upper_transitions,
  lower_transitions,
  middle_vertical_transitions,
  upper_side_bias,
  lower_side_bias
)
```

左右偏置编码：

| 编码 | 含义 |
|---:|---|
| 0 | 左右均衡 |
| 1 | 左侧黑色像素更多 |
| 2 | 右侧黑色像素更多 |

## 当前实验结果

测试集包含 10 个数字，每个数字包含 10 种样本，共 100 张合成增强图像。

扰动类型包括：

- 原始干净图像
- 向左、向右、向上、向下平移
- 低对比度
- 高对比度
- 轻度椒盐噪声
- 重度椒盐噪声
- 中心遮挡

| 方法 | 扫描线参数 | 去噪 | 准确率 | Invalid |
|---|---|---:|---:|---:|
| 默认扫描线 LUT | upper=80, lower=180, middle=80 | 否 | 76.00% | 23 |
| 优化扫描线 LUT | upper=55, lower=165, middle=70 | 否 | 81.00% | 19 |
| 优化扫描线 LUT + 3×3 多数滤波 | upper=55, lower=165, middle=70 | 是 | 100.00% | 0 |

评估结果位于 `data/scanline_eval_*`：

- `*_predictions.csv`：逐样本预测结果
- `*_summary.csv`：按数字和扰动类型汇总
- `*_confusion.csv`：混淆矩阵
- `*_errors.csv`：错误样本列表

## FPGA 综合结果

综合目标器件：

```text
xc7z010clg400-1
```

| 资源 | 使用量 | 可用量 | 利用率 |
|---|---:|---:|---:|
| Slice LUT | 598 | 17600 | 3.40% |
| Slice Registers | 412 | 35200 | 1.17% |
| Block RAM Tile | 0 | 60 | 0.00% |
| DSP | 0 | 80 | 0.00% |
| Bonded IOB | 35 | 100 | 35.00% |
| BUFGCTRL | 1 | 32 | 3.13% |

综合结果：

```text
0 errors
0 critical warnings
synth_design completed successfully
```

3×3 多数滤波器是当前设计的主要逻辑开销来源，但整个设计未使用 BRAM 和 DSP，适合轻量级 FPGA 边缘部署。

## 目录结构

```text
fpga_digit_ocr_project/
├── data/                    # 合成图像、增强图像和评估 CSV
├── docs/                    # 实验记录、流程图和项目进度日志
├── project_1/               # Vivado 工程文件
├── python_tools/            # Python 数据处理和算法评估脚本
├── rtl/                     # Verilog RTL 模块
├── tb/                      # Verilog Testbench
├── vivado/                  # 板级约束文件
├── .gitignore
└── README.md
```

## 主要 Python 工具

| 文件 | 功能 |
|---|---|
| `python_tools/generate_digits.py` | 生成 0–9 七段数字图像 |
| `python_tools/scanline_feature_test.py` | 提取扫描线特征 |
| `python_tools/lut_generate.py` | 生成并检查数字 LUT |
| `python_tools/augment_digits.py` | 生成增强测试集 |
| `python_tools/threshold_test.py` | 测试二值化阈值 |
| `python_tools/scanline_optimize.py` | 自动搜索扫描线位置 |
| `python_tools/evaluate_scanline.py` | 批量评估并输出统计结果 |

## 主要 RTL 模块

| 文件 | 功能 |
|---|---|
| `rtl/grayscale.v` | 灰度像素接口 |
| `rtl/binarize.v` | 阈值二值化 |
| `rtl/majority3x3.v` | 3×3 二值多数滤波 |
| `rtl/scanline_feature.v` | 扫描线跳变及偏置特征提取 |
| `rtl/digit_lut.v` | 五维特征到数字 0–9 的映射 |
| `rtl/top.v` | 完整 OCR 顶层流水线 |
| `rtl/led_selftest_top.v` | 不依赖摄像头的 LED 自测顶层 |
| `rtl/led_selftest_board_top.v` | LED 自测板级封装 |

## 环境要求

- Python 3.12 或兼容版本
- Python 脚本仅使用标准库，无需安装第三方包
- Xilinx Vivado，用于 RTL 仿真、综合和实现
- Git，用于版本管理

## 快速开始

在项目根目录中运行以下命令。

### 1. 生成基础数字图像

```powershell
python python_tools\generate_digits.py
```

输出目录：

```text
data/synthetic_images/
```

### 2. 提取扫描线特征

```powershell
python python_tools\scanline_feature_test.py
```

特征输出文件：

```text
data/digit_scanline_features.csv
```

### 3. 生成数字 LUT

```powershell
python python_tools\lut_generate.py
```

成功时应报告 LUT 不存在特征冲突。

### 4. 生成增强测试集

```powershell
python python_tools\augment_digits.py
```

输出目录：

```text
data/augmented_images/
```

该命令共生成 100 张 PGM 图像。

### 5. 测试二值化阈值

```powershell
python python_tools\threshold_test.py
```

结果保存到：

```text
data/threshold_eval.csv
```

### 6. 搜索扫描线参数

```powershell
python python_tools\scanline_optimize.py
```

当前搜索得到的较优参数为：

```text
upper_y  = 55
lower_y  = 165
middle_x = 70
```

### 7. 运行默认扫描线评估

```powershell
python python_tools\evaluate_scanline.py --output-prefix data\scanline_eval_default
```

### 8. 运行优化扫描线评估

```powershell
python python_tools\evaluate_scanline.py --upper-y 55 --lower-y 165 --middle-x 70 --output-prefix data\scanline_eval_optimized
```

### 9. 运行优化扫描线与多数滤波评估

```powershell
python python_tools\evaluate_scanline.py --upper-y 55 --lower-y 165 --middle-x 70 --denoise --output-prefix data\scanline_eval_optimized_denoise
```

当前增强测试集上的预期结果：

```text
Built LUT from 10 images; feature collisions=0
Evaluated 100 images: accuracy=1.0000, invalid=0, ambiguous=0
```

## Vivado 使用方法

1. 使用 Vivado 打开：

   ```text
   project_1/project_1.xpr
   ```

2. 确认 `rtl/` 和 `tb/` 中的文件已经加入工程。

3. 依次运行以下行为级仿真：

   - `tb_digit_lut`
   - `tb_majority3x3`
   - `tb_top`
   - `tb_led_selftest_top`

4. 将综合顶层设置为 `top`。

5. 运行 Synthesis，检查是否存在 error 或 critical warning。

6. 如需板级 LED 自测，可使用 `led_selftest_top` 或对应板级封装，并加载：

   ```text
   vivado/led_selftest_board.xdc
   ```

典型 Testbench 成功信息：

```text
tb_digit_lut PASS
tb_majority3x3 PASS
tb_top PASS
tb_led_selftest_top PASS
```

## 当前限制

- 当前测试数据为合成七段数字
- 增强测试集规模仅为 100 张图像
- 尚未建立真实摄像头图像数据集
- `roi_detect.v` 和 `trend_alarm.v` 目前为预留模块
- 尚未完成多数滤波版本的最终实现、时序和功耗报告归档
- 尚未加入传统机器学习、Tiny CNN 和量化模型对比
- 固定 ROI 和扫描线参数对旋转、缩放和透视变化的适应性有限
- 当前 100% 准确率不能直接代表真实环境中的识别性能

## 后续计划

- 采集真实数码管图像
- 扩充旋转、缩放、断笔和背景纹理扰动
- 实现自动 ROI 检测与几何校正
- 完成 Vivado Implementation、时序分析和功耗评估
- 增加决策树、SVM、MLP 和 Tiny CNN 基线
- 研究定点量化、模型压缩和 FPGA 部署对比
- 补充板级摄像头输入与实时显示链路

## 项目文档

更详细的设计过程和实验结果见：

- `docs/实验记录/第1阶段_穿线法Python验证.md`
- `docs/实验记录/第2阶段_消歧特征与RTL映射.md`
- `docs/实验记录/第3阶段_视觉算法鲁棒性评估.md`
- `docs/conversation_logs/2026-07-02_progress_log.md`
- `docs/conversation_logs/2026-07-02_project_completion_verification_checklist.md`

## 项目定位

本项目目前用于 FPGA 图像处理学习、实验验证和大学生创新项目展示。

推荐研究方向：

```text
Lightweight FPGA-oriented digit OCR with interpretable visual features
and hardware-software co-design
```

## License

仓库目前尚未添加开源许可证。如需公开复用、发布衍生版本或用于其他项目，请先补充合适的开源许可证。
