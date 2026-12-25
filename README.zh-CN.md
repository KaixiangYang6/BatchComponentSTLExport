# 批量导出部件 STL

**Batch Component STL Export v1.2.4** · Autodesk Fusion · Windows 和 macOS

在画布或浏览器中一次选中多个部件，将它们分别保存为二进制 STL 文件。导出前可以检查文件名、调整网格精度，并为整批文件添加统一后缀。

**语言设置**　插件启动时读取 Fusion 的界面语言。简体和繁体中文环境均显示简体中文，其他语言环境显示英文。切换 Fusion 语言后请重新启动 Fusion。无需另装语言包。

## 安装与升级

两种安装方式任选一种。升级前请先关闭 Fusion，用新文件夹替换原来的同名插件文件夹，避免同时加载两份插件。

### 方式一　安装 Bundle

1. 下载 [Bundle 安装包](https://github.com/KaixiangYang6/BatchComponentSTLExport/releases/download/v1.2.4/BatchComponentSTLExport_v1.2.4_bundle.zip) 并解压，得到 `BatchComponentSTLExport.bundle`。
2. 将整个 `.bundle` 文件夹复制到对应目录。不要单独复制 `Contents`，也不要再套一层同名文件夹。
3. 启动 Fusion，按 `Shift + S` 打开脚本和附加模块管理器，找到 `BatchComponentSTLExport`，打开运行开关。需要自动加载时，勾选启动时运行。

| Fusion 安装环境 | 插件目录 |
| --- | --- |
| Windows | `%APPDATA%\Autodesk\ApplicationPlugins` |
| macOS 官网版 | `~/Library/Application Support/Autodesk/ApplicationPlugins` |
| macOS App Store 版 | `~/Library/Containers/com.autodesk.mas.fusion360/Data/Library/Application Support/Autodesk/ApplicationPlugins` |

Windows 可将路径粘贴到文件资源管理器地址栏。macOS 在访达中按 `Command + Shift + G` 输入路径。没有 `ApplicationPlugins` 文件夹时可自行创建。

### 方式二　从本机加载 Python 插件

1. 下载 [手动安装包](https://github.com/KaixiangYang6/BatchComponentSTLExport/releases/download/v1.2.4/BatchComponentSTLExport_v1.2.4_ManualInstall.zip)，完整解压到长期保留的位置。
2. 在 Fusion 中按 `Shift + S`，点击 **+** 旁的下拉箭头，选择从设备加载脚本或附加模块（Script or add-in from device）。
3. 打开解压后的 `BatchComponentSTLExport` 文件夹，选择 `BatchComponentSTLExport.py`。保留同目录的清单文件和 `resources` 文件夹。
4. 打开该插件的运行开关，按需勾选启动时运行。

## 第一次导出

1. 在设计工作区的实用程序工具栏打开 **批量导出部件 STL**。
2. 在画布或左侧浏览器中选择部件实例。若点选实体后没有反应，请改选浏览器中的部件节点。
3. 确认**输出单位**。用于 3D 打印时，请与切片软件的单位保持一致。
4. **网格精度设置**默认折叠，精度为“中”。展开后可选高、中、低或自定义。自定义长度使用毫米，角度使用度，所有参数都要大于零，法线偏差不超过 180 度，长宽比不小于 1。
5. 核对文件名预览。仅选择一个部件且只生成一个文件时，可以直接修改文件名。后缀默认是 `V1`，例如 `外壳_V1.stl`。清空后缀即可导出 `外壳.stl`。
6. 点击 **导出选中部件**，选择输出文件夹。取消选取文件夹后可继续修改设置。已有文件不会被覆盖，重名时自动添加 `_002` 等编号。

## 部件筛选与常见问题

- **父部件有实体时**，插件将该部件实例作为一个导出目标。仅含草图的子部件不会单独生成文件。
- **父部件没有可见实体或网格时**，插件递归检查子部件。隐藏的分支、空部件和纯草图部件都会跳过。
- **按钮无法点击时**，先检查预览中是否有文件，再检查可见性和自定义精度参数。预览最多显示九行，空间不足时可在列表内滚动。
- **部分导出失败时**，查看输出目录中的 `BatchSTL_report_*.txt`。Fusion 或操作系统返回的原始错误可能保留英文，便于排查。修正后可重新选择部件并重试。
- **卸载时**，先停止插件并取消启动时运行。Bundle 用户关闭 Fusion 后移除对应的 `.bundle` 文件夹，手动安装用户从管理器中解除关联后再移除解压目录。

## 版本记录

- **v1.2.4**　新增简体中文界面、按钮、导出结果和失败报告，自动跟随 Fusion 语言。
- **v1.2.3**　面板随内容调整高度，精度设置默认折叠。
- **v1.2.2**　修复含草图子部件的装配导出和失败后重试问题。
- **v1.2.1**　优化界面并提供 Bundle 安装包。
- **v1.2.0**　首次发布多部件批量导出功能。

作者 Kai · [GitHub 项目主页](https://github.com/KaixiangYang6/BatchComponentSTLExport) · Instagram `@kaixiang_yang_`
