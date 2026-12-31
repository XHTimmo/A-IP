# A-IP · ICS55 模拟与混合信号 IP 库

面向 AI 辅助设计与 SoC 集成。每个 IP 是独立的 Git 子模块，主仓库用提交号固定组合版本。点击工程名可查看规格、接口、验证条件和已知问题。

## 第一阶段目标

覆盖 **CH32V103 全部公开的模拟与混合信号功能**。以 CH32V103R8T6 为完整配置，兼顾 48 脚型号。详见[覆盖矩阵、工艺差距与验收计划](docs/phase1-ch32v103.md)。目前已完成 [BGR、VREF 与 IREF 的联合仿真](docs/reference-chain.md)，并用带隙和电压缓冲器驱动 [PVD 八档门限联测](ics55_pvd/README.md)。后续工作包括片内宽压监测、PAD 核查、ADC 采样建立及 POR 快速欠压复测。

## 独立工程验收

[ICS55 Validation](ics55_validation/README.md) 独立运行 BGR、CMP、PVD、两级 OTA 和 LDO 前仿并复算本地证据。五项电气检查均通过。CMP 和 OTA 通过本轮工程门槛，BGR、PVD 和 LDO 分别有 9 条、23 条和 4 条未关闭的 ERC 提示。详见[看板数据](ics55_validation/reports/dashboard.json)及[故障注入结果](ics55_validation/reports/mutations.json)。

```sh
make validation-test           # 平台离线自检
# 按 ics55_validation/local.mk.example 配置本机模型和工具
make smoke IP=cmp
make validate IP=bgr JOBS=8
make validate IP=ota JOBS=8
make validate IP=ldo JOBS=8
make regression                # 五个 IP 的标准前仿
make mutation-test             # 临时网表故障注入
make dashboard                 # 生成 ics55_validation/runs/dashboard.html
make gate                      # 缺证据或仍有阻断项时返回非零
```

验收命令直接读取指定子库，按本次被测版本记录证据。新克隆没有授权环境中的原始失配、后仿和物理检查记录，需按子项目说明重建。公开看板为固定版本的快照。

## 电源管理子系统

[ICS55 PMU 0.2.0](ics55_pmu/HARDWARE.md) 使用片内 AON 监控、LSI 时钟、电平转换和栅极驱动，从 AVDD 启动 BGR、VREF、PVD、LDO 和 POR，支持 RUN、SLEEP、STOP、STANDBY。已检查 [17 组 RTL 在线闭环](ics55_pmu/reports/island.csv)、[17 组 9T 功能网表在线闭环](ics55_pmu/reports/mapped.csv)及[五角宏提取冷启动](ics55_pmu/reports/island_pex.csv)。另有 [TT 全晶体管冷启动](ics55_pmu/reports/cdl_boot.json)，仅 AVDD 激励，699.41 µs 释放复位。仍需片外分压和储能网络，启动浪涌、VAON 下冲及顶层物理实现未签核，[系统放行仍阻断](ics55_validation/reports/island.json)。

```sh
make pmu-test   # 无 PDK，运行 RTL 和综合后回放
make island-audit  # 自主启动版，需本地原始仿真证据
make island-gate   # 存在系统阻断时返回非零
make pmu-audit     # 兼容 0.1.0 外接常开域迭代测试
```

## 模拟基础单元库

[ICS55 AnalogLib](ics55_analoglib/README.md) 提供 12 个参数化基础单元、SPICE 和 Xschem 视图、直流表征与 gm/Id 尺寸初选。先查[单元目录](ics55_analoglib/views/cells.json)，再用[五管 OTA 组合示例](ics55_analoglib/ota_demo.cir)了解连接方式。基础库还提供组合网表、参数化版图和 RC 提取工具。完整应用见 [Bandgap 设计与验证](ics55_bgr/README.md)。

```sh
make -C ics55_analoglib test
# 按子库 local.mk.example 配置本地模型和工具后执行
make -C ics55_analoglib verify
```

## 已纳入的功能 IP

| 工程 | 用途与接口 | 当前评估边界 |
| --- | --- | --- |
| [LSI](ics55_lsi/README.md) | 自启动慢时钟，3.0–3.6 V，50 fF 测试负载 | 0.1.0，频率 29.38–52.96 kHz，未达到低功耗目标 |
| [AON](ics55_aon/README.md) | 常开监控和独立缓冲供电启动支路 | 0.1.0，监控宏已做五角后仿，12 条 ERC 待复核，启动支路为原理图级 |
| [Bandgap](ics55_bgr/README.md) | 3.0–3.6 V 供电，1.2 V 常开参考源，5 bit 静态修调 | 0.1.0 工程版，已做五角后仿。上电需保护后级，9 条 PNP ERC 待复核 |
| [VREF](ics55_vref/README.md) | 1.2 V 参考缓冲，外部使能，0–50 µA 负载测试 | 0.1.0 工程版，已测 2/10 pF，待验证 ADC 采样电容 |
| [IREF](ics55_iref/README.md) | 10 µA 高侧电流源，独立 5 bit 修调 | 0.1.0 工程版，使能瞬间可达 21.41 µA |
| [OTA](ics55_ota/README.md) | 五管对照与两级 Miller 补偿放大器，3.0–3.6 V | 0.1.0 工程版，两级已测 1/5/10 pF，接功率管须重新验证环路 |
| [LDO](ics55_ldo/README.md) | 3.0–3.6 V 转 1.2 V，正常 10 mA、低功耗 100 µA，带 PG 和限流 | 0.1.0 预览，先建立 VREF。需片外 470/680 nF 与 4.7/5.6 Ω 串联支路。限流无热关断，4 条 ERC 待复核 |
| [CMP](ics55_cmp/README.md) | 连续时间比较器，反馈迟滞可选，带使能 | 0.1.0 工程版，已测 0.6/1.0/1.4 V 共模与 100 fF 负载 |
| [PVD](ics55_pvd/README.md) | 八档电压监测、双边沿 IRQ 与停钟唤醒请求 | 0.1.0 工程版，需独立供电和外部分压，默认 ERC 23 条提示 |
| [POR/BOR](ics55_por/README.md) | 1.2 V Core 和 3.3 V IO 双电源监测，低有效复位，可选同步释放 | P2 工程预览，快速欠压测试有越界样本 |
| [TouchKey](ics55_touchkey/README.md) | 单通道电容触摸，双档充电计时，32 位 APB | B7 工程预览，带 PAD 版本仍有 DRC 和 LVS 问题 |

以上工程均未完成流片签核。使用与分发范围见 [LSI 声明](ics55_lsi/NOTICE.md)、[AON 声明](ics55_aon/NOTICE.md)、[BGR 声明](ics55_bgr/NOTICE.md)、[VREF 声明](ics55_vref/NOTICE.md)、[IREF 声明](ics55_iref/NOTICE.md)、[OTA 声明](ics55_ota/NOTICE.md)、[LDO 声明](ics55_ldo/NOTICE.md)、[CMP 声明](ics55_cmp/NOTICE.md)、[PVD 声明](ics55_pvd/NOTICE.md)、[POR 声明](ics55_por/NOTICE.md) 和 [TouchKey 声明](ics55_touchkey/NOTICE.md)。

## 使用

在主仓库根目录执行 `make list` 查看提交。行首 `-` 表示未初始化，`+` 表示当前提交与索引不一致。新克隆用 `make init` 检出固定版本。已有开发分支时先检查本地状态，`make init` 可能切换子模块的 HEAD。

所有仓库均公开。子模块使用相对地址，可以通过 HTTPS 匿名递归克隆。子仓库和目录统一命名为 `ics55_<名称>`，例如 `ics55_bgr`。从旧版升级时，建议在新目录递归克隆，保留原工作树中的本地分支、`local.mk` 和验收记录。迁移本机配置时请检查依赖路径，历史证据请使用生成时的提交回放。

```sh
git clone --recurse-submodules https://github.com/XHTimmo/A-IP.git
cd A-IP
make check
```

- `make check` 核对子模块的 HEAD 和主仓库索引，列出本地改动。允许存在开发中的文件。
- `make test` 在当前工作树逐个运行基础库检查和数字回归，需要 GNU Make、Python 3.10+、Icarus Verilog、Yosys 和 C11 编译器。可单独运行 `make -C ics55_por test`。
- 模拟和物理验证按各工程 `local.mk.example` 配置本地依赖。数字回归无法证明模拟指标、版图或签核结果。

## 许可证

主库、Validation、AnalogLib、PMU、LSI、AON、BGR、VREF、IREF、OTA、LDO、CMP、PVD、POR/BOR 和 TouchKey 公开发布的原创内容统一采用 [Apache License 2.0](LICENSE)（`Apache-2.0`）。第三方材料和外部依赖适用各自的许可条款。授权不涵盖内部验证包、外部 PDK 和商业工具。

## 新增与升级 IP

新工程使用 `ics55_<名称>` 作为根目录名，原创内容沿用 Apache-2.0，提供 `LICENSE`、`README.md`、交付范围说明和 `make test`。源码包中一并收录 `LICENSE`。在 README 中写明端口、电源域、性能指标、验证条件、证据位置和未通过项。

```sh
git submodule add <仓库URL> ics55_<名称>
```

在上表登记工程，执行 `make check` 和 `make test`，提交 `.gitmodules`、子模块指针和本页。升级时先在子仓库提交并确保目标提交可获取，再在主仓库执行 `git add <工程目录>`，用 `git diff --cached --submodule=log` 核对版本变化后提交。
