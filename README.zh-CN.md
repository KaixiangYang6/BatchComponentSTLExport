# 批量导出部件 STL

**Batch Component STL Export v1.3.1** · Autodesk Fusion · Windows 和 macOS

选中父级装配后，直接在导出清单里勾选需要打印的结构件，取消勾选螺丝、螺母等紧固件。每个勾选的部件实例会分别生成一个二进制 STL 文件。清单中的操作不会改变 Fusion 里的选择、可见性或装配结构。

[下载 Bundle 安装包](https://github.com/KaixiangYang6/BatchComponentSTLExport/releases/download/v1.3.1/BatchComponentSTLExport_v1.3.1_bundle.zip) · [下载手动安装包](https://github.com/KaixiangYang6/BatchComponentSTLExport/releases/download/v1.3.1/BatchComponentSTLExport_v1.3.1_ManualInstall.zip) · [English](README.md)

**语言设置**　插件启动时读取 Fusion 的界面语言。简体和繁体中文环境均显示简体中文，其他语言环境显示英文。切换 Fusion 语言后请重新启动 Fusion。无需另装语言包。

## 打开导出清单

在 Fusion 的“设计”工作区，以下三个入口都能打开 **批量导出部件 STL** 面板。

| 入口 | 操作 |
| --- | --- |
| **实体（SOLID）→ 导出（Export）** | 点击“选择（Select）”左侧“导出”面板中的插件图标。 |
| **部件右键菜单** | 在左侧浏览器中右键点击部件，选择 **批量导出部件 STL**。如果菜单里有 **另存为网格（Save As Mesh）**，插件入口就在它下方。 |
| **实用程序（Utilities）→ 附加模块（Add-ins）** | 点击原有的插件图标。 |

要一次导出多个部件，可以先多选，再右键点击其中一个。打开清单时会沿用这次选择。如果右键菜单里没有插件，请先结束当前命令，再右键点击部件节点。只选中面或实体时不会显示该入口。

## 安装与升级

两种安装方式任选一种。升级前请先关闭 Fusion，用新文件夹替换原来的同名插件文件夹，避免同时加载两份插件。

### 方式一　安装 Bundle

1. 下载 [Bundle 安装包](https://github.com/KaixiangYang6/BatchComponentSTLExport/releases/download/v1.3.1/BatchComponentSTLExport_v1.3.1_bundle.zip) 并解压，得到 `BatchComponentSTLExport.bundle`。
2. 将整个 `.bundle` 文件夹复制到对应目录。不要单独复制 `Contents`，也不要再套一层同名文件夹。
3. 启动 Fusion，按 `Shift + S` 打开脚本和附加模块管理器，找到 `BatchComponentSTLExport`，打开运行开关。需要自动加载时，勾选启动时运行。

| Fusion 安装环境 | 插件目录 |
| --- | --- |
| Windows | `%APPDATA%\Autodesk\ApplicationPlugins` |
| macOS 官网版 | `~/Library/Application Support/Autodesk/ApplicationPlugins` |
| macOS App Store 版 | `~/Library/Containers/com.autodesk.mas.fusion360/Data/Library/Application Support/Autodesk/ApplicationPlugins` |

Windows 可将路径粘贴到文件资源管理器地址栏。macOS 在访达中按 `Command + Shift + G` 输入路径。没有 `ApplicationPlugins` 文件夹时可自行创建。

### 方式二　从本机加载 Python 插件

1. 下载 [手动安装包](https://github.com/KaixiangYang6/BatchComponentSTLExport/releases/download/v1.3.1/BatchComponentSTLExport_v1.3.1_ManualInstall.zip)，完整解压到长期保留的位置。
2. 在 Fusion 中按 `Shift + S`，点击 **+** 旁的下拉箭头，选择从设备加载脚本或附加模块（Script or add-in from device）。
3. 打开解压后的 `BatchComponentSTLExport` 文件夹，选择 `BatchComponentSTLExport.py`。保留同目录的清单文件和 `resources` 文件夹。
4. 打开该插件的运行开关，按需勾选启动时运行。

## 示例　从 9 个部件中只导出 3 个结构件

1. 在左侧浏览器中右键点击父级装配，选择 **批量导出部件 STL**。假设清单列出 9 个可导出的子部件，顶部会显示 **已勾选 9 / 9**。
2. 点击 **按名称排除…**。默认关键词为 `螺钉 螺丝 螺母 screw nut bolt`。先检查高亮的行。默认关键词不含 `M3`，因此 `前桥 M3 打印孔` 这样的结构件会保留勾选。
3. 如果高亮的是 6 个紧固件，点击 **排除 6 项**。此时清单显示 **已勾选 3 / 9**。如有误选，可以单独重新勾选，也可以点击 **撤销**。
4. 核对 3 个文件名，点击 **导出选中部件**，选择输出文件夹。

如果父部件自身带有可见实体或网格，清单会将它作为一个整体。此时如需单独导出其中的子部件，请在 Fusion 中直接选中相应的子部件。

## 导出清单操作

| 操作 | 使用方法 |
| --- | --- |
| 单独勾选或排除 | 点击复选框或整行。取消勾选后，该行仍会显示，并标记为“已排除”。 |
| 全选或全不选 | 点击“已勾选”左侧的复选框。横杠表示只勾选了部分部件。 |
| 连续勾选或取消 | 先点击区间的起始行，再按住 `Shift` 点击末行。两行之间的所有项目（含首尾）都跟随最后一次点击后的状态。 |
| 按名称排除 | 多个关键词用空格或逗号分隔，部件名称包含其中任意一个就会高亮，英文不区分大小写。只匹配仍勾选的行，文件名后缀不参与匹配。 |
| 取消或撤销 | 确认前可点 **取消**。确认后，只要清单中的部件及顺序未变，就可以点 **撤销** 恢复上一步勾选。 |

同名部件的不同实例可以分别勾选。鼠标悬停在长名称上可查看完整名称和装配路径。修改后缀会保留勾选状态，关闭插件面板后本次勾选会清空。

## 导出步骤

1. 从 **实体 → 导出**、**实用程序 → 附加模块** 或部件右键菜单打开 **批量导出部件 STL**。
2. 核对已选部件。需要增加部件时，可在画布或左侧浏览器中继续选择部件实例。
3. 确认**输出单位**。用于 3D 打印时，请与切片软件的单位保持一致。
4. **网格精度设置**默认折叠，精度为“中”。展开后可选高、中、低或自定义。自定义长度使用毫米，角度使用度，所有参数都要大于零，法线偏差不超过 180 度，长宽比不小于 1。
5. 在 **输出** 清单里勾选要导出的部件。即使最初选中了整个装配，只要清单中仅勾选一项，就能修改 **文件名**。后缀默认是 `V1`，例如 `外壳_V1.stl`。清空后缀即可导出 `外壳.stl`。
6. 点击 **导出选中部件**，选择输出文件夹。取消选取文件夹后可继续修改设置。已有文件不会被覆盖，重名时自动添加 `_002` 等编号。实际编号会根据所选目录中的现有文件调整。
7. 在结果窗口查看成功、失败和本次排除的数量。

## 部件筛选与常见问题

- **父部件自身带有可见实体或网格时**，插件将该部件实例作为一个导出目标。仅含草图的子部件不会单独生成文件。
- **父部件没有可见实体或网格时**，插件递归检查子部件。隐藏的分支、空部件和纯草图部件都会跳过。
- **按钮无法点击时**，请确保至少勾选一项，确认或取消正在进行的按名称排除操作，再检查部件可见性和自定义精度参数。预览最多显示九行，空间不足时可在列表内滚动。
- **部分导出失败时**，查看输出目录中的 `BatchSTL_report_*.txt`。Fusion 或操作系统返回的原始错误可能保留英文，便于排查。修正后可重新选择部件并重试。
- **卸载时**，先停止插件并取消启动时运行。Bundle 用户关闭 Fusion 后移除对应的 `.bundle` 文件夹，手动安装用户从管理器中解除关联后再移除解压目录。

## 版本记录

- **v1.3.1**　新增 SOLID 工具栏的“导出”面板和部件右键菜单入口，支持直接带入单选或多选的部件。保留实用程序中的原有入口。
- **v1.3.0**　新增导出清单，支持逐项勾选、全选、Shift 连选、按名称预览排除和撤销。勾选数量与文件名实时更新，导出结果显示排除数量。
- **v1.2.4**　新增简体中文界面、按钮、导出结果和失败报告，自动跟随 Fusion 语言。
- **v1.2.3**　面板随内容调整高度，精度设置默认折叠。
- **v1.2.2**　修复含草图子部件的装配导出和失败后重试问题。
- **v1.2.1**　优化界面并提供 Bundle 安装包。
- **v1.2.0**　首次发布多部件批量导出功能。

作者 Kai · [GitHub 项目主页](https://github.com/KaixiangYang6/BatchComponentSTLExport) · Instagram `@kaixiang_yang_`
