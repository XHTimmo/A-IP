# A-IP · ICS55 模拟与混合信号 IP 库

面向 AI 辅助设计与 SoC 集成。每个 IP 是独立的 Git 子模块，主仓库用提交号固定组合版本。点击工程名可查看规格、接口、验证条件和已知问题。

| 工程 | 用途与接口 | 当前评估边界 |
| --- | --- | --- |
| [POR/BOR](ics55_ecos_por/README.md) | 1.2 V Core 和 3.3 V IO 双电源监测，低有效复位，可选同步释放 | P2 工程预览，快速欠压测试有越界样本 |
| [TouchKey](ics55_ecos_touchkey/README.md) | 单通道电容触摸，双档充电计时，32 位 APB | B7 工程预览，带 PAD 版本仍有 DRC 和 LVS 问题 |

两项均未完成流片签核。使用与分发范围见 [POR 声明](ics55_ecos_por/NOTICE.md) 和 [TouchKey 声明](ics55_ecos_touchkey/NOTICE.md)。

## 使用

在主仓库根目录执行 `make list` 查看提交。行首 `-` 表示未初始化，`+` 表示当前提交与索引不一致。新克隆用 `make init` 检出固定版本。已有开发分支时先检查本地状态，`make init` 可能切换子模块的 HEAD。

**远端配置**　POR 当前仅在本机建仓。`.gitmodules` 约定其远端为与主仓库同级的 `../ics55_ecos_por.git`。跨机器克隆前需把 POR 固定提交发布到可访问的仓库，若地址不同用 `git submodule set-url ics55_ecos_por <URL>` 更新并提交。TouchKey 沿用原 GitHub SSH 地址。

- `make check` 核对子模块的 HEAD 和主仓库索引，列出本地改动。允许存在开发中的文件。
- `make test` 在当前工作树逐个运行数字回归，需要 GNU Make、Python 3.10+、Icarus Verilog、Yosys 和 C11 编译器。可单独运行 `make -C ics55_ecos_por test`。
- 模拟和物理验证按各工程 `local.mk.example` 配置本地依赖。数字回归无法证明模拟指标、版图或签核结果。

## 新增与升级 IP

新工程使用 `ics55_ecos_<名称>` 作为根目录名，提供 `README.md`、交付范围说明和 `make test`。在 README 中写明端口、电源域、性能指标、验证条件、证据位置和未通过项。

```sh
git submodule add <仓库URL> ics55_ecos_<名称>
```

在上表登记工程，执行 `make check` 和 `make test`，提交 `.gitmodules`、子模块指针和本页。升级时先在子仓库提交并确保目标提交可获取，再在主仓库执行 `git add <工程目录>`，用 `git diff --cached --submodule=log` 核对版本变化后提交。
