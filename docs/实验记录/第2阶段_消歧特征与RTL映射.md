# 第2阶段：消歧特征与 RTL 映射

## 1. 阶段目标

第1阶段三条穿线特征可以区分大部分数字，但数字 2、3、5 都得到
`(2,2,6)`，存在 LUT 冲突。本阶段保留原有三条扫描线跳变次数，
新增低成本方向特征，使 0-9 全部可以唯一映射，并给出 RTL 实现入口。

## 2. 新增特征

新增两个水平线方向特征：

- `upper_side_bias`：上水平扫描线左半区和右半区黑像素数量比较。
- `lower_side_bias`：下水平扫描线左半区和右半区黑像素数量比较。

方向编码如下：

| 编码 | 含义 |
|---:|---|
| 0 | 左右均衡 |
| 1 | 左侧黑像素更多 |
| 2 | 右侧黑像素更多 |

最终特征向量为：

```text
(upper_transitions,
 lower_transitions,
 middle_vertical_transitions,
 upper_side_bias,
 lower_side_bias)
```

## 3. 结果

运行：

```powershell
python python_tools\scanline_feature_test.py
python python_tools\lut_generate.py
```

得到 10 个互不冲突的特征：

| 数字 | 特征向量 |
|---:|:---|
| 0 | `(4,4,4,0,0)` |
| 1 | `(2,2,0,2,2)` |
| 2 | `(2,2,6,2,1)` |
| 3 | `(2,2,6,2,2)` |
| 4 | `(4,2,2,0,2)` |
| 5 | `(2,2,6,1,2)` |
| 6 | `(2,4,6,1,0)` |
| 7 | `(2,2,2,2,2)` |
| 8 | `(4,4,6,0,0)` |
| 9 | `(4,2,6,0,2)` |

第1阶段的冲突项：

```text
2 / 3 / 5 -> (2,2,6)
```

现在被方向特征拆分为：

```text
2 -> (2,2,6,2,1)
3 -> (2,2,6,2,2)
5 -> (2,2,6,1,2)
```

## 4. 已更新文件

- `python_tools/scanline_feature_test.py`
  - 增加左右半区黑像素计数。
  - 输出五元组特征向量。
- `python_tools/lut_generate.py`
  - 生成第二版唯一 LUT。
  - 如果仍存在冲突，会直接退出报错。
- `data/digit_scanline_features.csv`
  - 保存每个数字的跳变次数、左右半区计数和方向特征。
- `data/scanline_lut.py`
  - 保存 Python 版 LUT。
- `docs/实验记录/数字_特征向量_LUT映射表.csv`
  - 保存带唯一性检查的 LUT 表。
- `rtl/grayscale.v`
- `rtl/binarize.v`
- `rtl/scanline_feature.v`
- `rtl/digit_lut.v`
- `rtl/top.v`
- `tb/tb_digit_lut.v`
- `tb/tb_top.v`

## 5. RTL 映射说明

RTL 采用流式像素输入：

- `pixel_in`：8 位灰度像素。
- `x, y`：当前像素坐标。
- `pixel_valid`：当前像素有效。
- `frame_start`：一帧开始，清空统计寄存器。
- `frame_done`：一帧结束，锁存特征并输出识别结果。

模块关系：

```text
grayscale -> binarize -> scanline_feature -> digit_lut
```

其中 `scanline_feature.v` 只在固定 ROI 和三条扫描线上统计，因此资源开销较小。

## 6. 下一步建议

下一步可以进入第3阶段：

1. 在 Vivado 中加入 `rtl/*.v` 和 `tb/*.v`。
2. 先仿真 `tb_digit_lut.v`，确认 LUT 映射无误。
3. 再仿真 `tb_top.v`，确认从像素流到识别结果的完整链路。
4. 仿真通过后，再把真实摄像头/图像输入模块接到 `top.v`。

## 7. LED 自测试

为了先上板观察 LUT 是否工作，新增了不依赖摄像头的 LED 自测试顶层：

- `rtl/led_selftest_top.v`
- `tb/tb_led_selftest_top.v`

该顶层内部每秒轮流送入 0-9 的特征向量，然后经过 `digit_lut` 输出识别结果。

上板时将综合顶层设置为：

```text
led_selftest_top
```

端口连接建议：

| 端口 | 连接 |
|---|---|
| `clk` | 板载系统时钟 |
| `rst` | 按键或复位信号，高有效 |
| `led_digit[3:0]` | 4 个 LED，显示识别数字的二进制值 |
| `led_valid` | 1 个 LED，表示 LUT 输出有效 |

观察效果：

```text
led_digit = 0000 -> 数字 0
led_digit = 0001 -> 数字 1
led_digit = 0010 -> 数字 2
...
led_digit = 1001 -> 数字 9
```

如果 `led_valid` 常亮，且 `led_digit[3:0]` 按 0 到 9 循环，说明 LUT 映射链路可以上板工作。
