Batch Component STL Export v1.2.0
=================================
开发者信息 / 原作者
------------------
原作者：Kai
小红书用户名：Kai
抖音名：Kai
B站 ID：装置设计Kai
Instagram账号：kaixiang_yang_
开发日期：2026年12月14日

v1.2.0 更新：版本、开发者信息与开发日期
---------------------------------------
开发日期：2026年12月14日。
1. 插件版本号更新为 1.2.0。
2. Autodesk 插件清单中的 author 更新为 Kai。
3. 在插件说明与中文 README 中补充原作者及社交账号信息。
4. 本次仅更新版本和署名信息，不改变 v1.1.6.2 的导出行为与界面。

v1.1.6.2 更新：纯文件名清单与垂直滚动
--------------------------------------
1. Files to be exported 文本框只显示最终 STL 文件名，每个文件名独占一行。
2. 移除清单内部的数量标题、HTML 粗体、换行标签、项目符号及其他提示文字。
3. 文本框固定显示 8 行；当文件名超过可显示行数时，Fusion 自动显示垂直滚动条。
4. 空清单保持空白，不额外显示“No visible export targets”等状态文字。
5. 保留独立的“Existing files are never overwritten.”防覆盖提示。

用途：将选中的 Component 实例（Occurrence）批量导出为本地独立 Binary STL 文件。
不修改设计，不打开切片软件，不要求安装其他 Python 库。

v1.1.6.1 更新：首次打开自动展开完整面板
--------------------------------------
1. 基于 v1.1.6，不包含 v1.1.7 及后续 Palette 改版。
2. 使用 Fusion Command.setDialogSize(400, 0)，让 Fusion 根据全部命令输入自动计算面板高度。
3. 初次打开及后续重新打开时，面板会展开到足以显示底部 Export Selected 按钮；用户仍可手动调整窗口大小。
4. 不改变 Occurrence 选择、可见性过滤、STL 导出、文件命名、精度、单位、文件清单及自动打开目录逻辑。

v1.1.6 更新：动态导出文件命名清单
--------------------------------------
1. Output 面板底部动态显示当前选择经过可见性过滤后即将导出的完整 STL 文件名清单。
2. 选择、单文件自定义名称或 Filename Suffix 变化时，文件清单实时更新。
3. 如果之前已选择过输出目录，预览会同时考虑该目录中已存在的文件，并按实际导出规则显示 _002、_003 等防覆盖编号。首次选择目录或更换为其他目录时，若存在同名文件，实际导出会自动追加编号。
4. 移除原有文件名状态说明和其他底部提示，仅保留“Existing files are never overwritten.”提示。

继承 v1.1.5 可见性功能
----------------------
1. 不论在视窗还是 Browser 中选择 Occurrence，导出前都会检查 Fusion 的有效可见性。
2. 使用 Occurrence.isVisible 判断实际可见状态，而不是只检查当前 Occurrence 的灯泡。
   该属性考虑装配上下文中的父级可见性。
3. 选中的 Occurrence 如果包含子级 Occurrences，则将它作为层级容器，不直接导出父级；
   递归检查其子级，只导出可见的末级（没有子级 Occurrences）实例，每个实例单独生成 STL。
4. 隐藏的 Occurrence 不导出，也不会继续遍历其子级。即使隐藏父级下面某个子级的灯泡单独开启，
   只要父级有效不可见，该分支仍全部跳过。
5. 如果无法读取某个 Occurrence 的可见性或子级层级，为避免意外把隐藏子组件导出，采用安全策略跳过该分支。
6. 只有解析到至少一个可见导出目标时，Export Selected 按钮才启用；全部隐藏或不可检查时按钮禁用。
7. 如果一个选择最终解析为多个可见末级实例，File Name 完整重命名字段自动禁用；
   如果恰好一个选中根节点解析为一个可见导出实例，则允许完整自定义文件名。
8. 导出结果摘要显示已导出实例、展开的父级容器、跳过的隐藏分支及无法检查的分支数量。

继承功能
--------
- Fusion 蓝色 Export Selected HTML 按钮；取消目标文件夹选择后插件面板保持打开。
- 可选 Open output folder after export，默认不勾选。
- Occurrence 选择机制保持不变；不接受 Body、Face 或根组件。
- Format 固定 STL (Binary)。Unit Type：Centimeter / Millimeter / Meter / Inch / Foot。
- Refinement：High / Medium（默认）/ Low / Custom。
- 单一导出目标时 File Name 可完整自定义；多目标时只使用各组件名称和 Filename Suffix。
- Filename Suffix 默认 V1，可自定义或留空。
- 已存在文件不会覆盖；自动追加 _002、_003 等编号。

安装（Windows）
----------------
1. 解压 ZIP，保留 BatchComponentSTLExport 文件夹及内部结构（包括 resources/export_button.html）。
2. Fusion 中按 Shift+S，打开 Scripts and Add-Ins，切换到 Add-Ins。
3. 点击 +（或 Add from device / Add existing），选择解压后的插件文件夹。
4. 选中 BatchComponentSTLExport，点击 Run。可启用 Run on Startup。
5. Design > Utilities > Add-Ins 面板出现 Batch Component STL Export。

从旧版升级
----------
在 Scripts and Add-Ins 中 Stop 旧插件，关闭 Fusion（推荐），备份旧文件夹，
用新版同名文件夹覆盖原路径，确保 resources/export_button.html 一并复制，
重启 Fusion 再 Run。插件 ID 与命令 ID 保持不变。

可见性规则示例
--------------
A. 选中一个可见父级装配，下面有 Child-A（可见）、Child-B（隐藏）、Child-C（可见）：
   只导出 Child-A 和 Child-C（若它们还有子级，则继续向下递归到可见末级实例）。
B. 选中一个隐藏父级装配，即使其子级的灯泡单独开启：整个分支不导出。
C. 直接选择一个隐藏子级：不导出。
D. 直接选择一个可见末级组件：正常导出。
E. 同时选择父级和其子级：按 Occurrence 完整路径去重，不重复导出。

注意事项
--------
- 本版本把包含子级 Occurrences 的选中父级视为装配容器，不导出父级自身的直接 Body；只导出其可见末级子 Occurrence。
  这是为了避免父级 STL 导出时把隐藏子级几何一起带出。
- 因此，如果父级本身也有需要打印的独立 Body，而它同时包含子级 Occurrences，当前规则会跳过父级自身 Body。
  如需该类混合结构的父级 Body 也导出，应另行设计“父级自有 Body + 可见子 Occurrence”模式。
- 当前过滤对象是 Occurrence 级别的可见性；不改变 Body 自身的隐藏状态，也不改变模型。
- STL 不存储单位；导入切片软件时应匹配导出 Unit Type。


测试说明
--------
本包通过 Python 语法检查、模拟 Occurrence 树的可见性递归测试、命名逻辑检查及 ZIP 完整性检查。面板高度使用 Fusion 官方 setDialogSize(width, 0) 自动适配所有输入；尚未在真实 Fusion 360 会话中运行。
已在真实 Fusion 360 会话中运行，通过实机验收。

Autodesk API 参考：
https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/fusion_Occurrence_isVisible.htm
https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/fusion_Occurrence_isLightBulbOn.htm
https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/fusion_Occurrence_childOccurrences.htm
https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/fusion_ExportManager_createSTLExportOptions.htm
