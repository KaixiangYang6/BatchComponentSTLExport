# Batch Component STL Export 1.4.0
import adsk.core
import adsk.fusion
import os
import json
import math
import re
import struct
import tempfile
import traceback
import sys
import subprocess
from pathlib import Path
from typing import NamedTuple

CMD_ID = 'Local_BatchComponentSTLExport_v1'
CMD_NAME = 'Batch Component STL Export'
PANEL_ID = 'SolidScriptsAddinsPanel'
SOLID_PANEL_ID = 'Local_BatchComponentSTLExport_ExportPanel'
SOLID_TAB_ID = 'SolidTab'
MESH_COMMAND_ID = 'FusionSaveAsSTLCommand'
WORKSPACE_ID = 'FusionSolidEnvironment'
APP = None
UI = None
_handlers = []
_menu_handler = None
_sessions = {}
_last_folder = ''
DEFAULT_REFINEMENT = 'Medium'
PANEL_HEIGHT_RATIO = 0.96  # Fraction of Fusion's current drawing viewport.
UNIT_ENUM_NAMES = {
    'Centimeter': 'CentimeterDistanceUnits',
    'Millimeter': 'MillimeterDistanceUnits',
    'Meter': 'MeterDistanceUnits',
    'Inch': 'InchDistanceUnits',
    'Foot': 'FootDistanceUnits',
}
CUSTOM_FIELDS = ('surface', 'normal', 'edge', 'ratio')


_chinese = False
_ZH = {
    "Export whole assemblies": "整体导出父级装配",
    "Off: separate the parent's own bodies and each child. On: one binary STL per selected assembly, including all visible descendants regardless of split-mode exclusions.": "默认将父级自身实体和子部件分开导出。勾选后，每个选中的装配生成一个二进制 STL，包含所有可见子级，不沿用拆分模式的排除项。",
    "Cannot position assembly geometry.": "无法计算装配中部件的相对位置。",
    "Mode: ": "导出模式：",
    "Whole assemblies": "整体导出父级装配",
    "Separate components": "拆分自身实体与子部件",
    "Excluded from export: ": "本次排除：",
    "Edit the name when exactly one item is checked. The suffix is added automatically.": "仅勾选一项时可编辑文件名。插件会自动追加后缀。",
    "Batch Component STL Export": "批量导出部件 STL",
    "Export": "导出",
    "Close": "关闭",
    "Components": "部件",
    "Select component instances in the Browser or graphics window (not Bodies). Select visible components with solid or mesh bodies, or assemblies containing them.": "请在浏览器或绘图区选择包含可见实体或网格的部件或装配。请选中部件节点，不要直接选择实体。",
    "Format": "格式",
    "STL (Binary)": "STL（二进制）",
    "Unit Type": "输出单位",
    "Centimeter": "厘米",
    "Millimeter": "毫米",
    "Meter": "米",
    "Inch": "英寸",
    "Foot": "英尺",
    "Refinement Settings": "网格精度设置",
    "Refinement": "网格精度",
    "High": "高",
    "Medium": "中",
    "Low": "低",
    "Custom": "自定义",
    "Surface Deviation (mm)": "曲面偏差（毫米）",
    "Normal Deviation (deg)": "法线偏差（度）",
    "Maximum Edge Length (mm)": "最大边长（毫米）",
    "Aspect Ratio": "长宽比",
    "Output": "输出",
    "File Name": "文件名",
    "Filename Suffix": "文件名后缀",
    "Files to be exported": "待导出文件",
    "Existing files are never overwritten.": "已有文件不会被覆盖。",
    "Open output folder after export": "导出后打开文件夹",
    "Enabled only when exactly one component occurrence is selected. Enter the complete file name without .stl; an optional .stl extension is accepted. The suffix is appended afterward.": "仅在选中一个部件且只导出一个文件时可编辑。可省略 .stl 扩展名，插件会自动添加下方设置的后缀。",
    "Appended to the file name, for example RobotHead_V1.stl. Always available. Leave blank to omit the suffix.": "例如，输入 V1 会生成“机器人头部_V1.stl”。留空则不添加后缀。",
    "Automatically open the selected output folder after at least one STL has been exported successfully.": "成功导出至少一个 STL 文件后，自动打开输出文件夹。",
    "Export selected components. Existing files are never overwritten.": "导出选中的部件。遇到重名文件时自动编号。",
    "Export selected components to independent local STL files.": "将选中的部件分别导出为本地 STL 文件。",
    "Design > Utilities > Add-Ins toolbar panel was not found.": "在“设计 > 实用程序”中找不到附加模块工具栏。",
    "Unavailable": "不可用",
    "Native Fusion preset (read-only).": "Fusion 预设参数（只读）",
    "Preset unavailable; select a component to retry.": "无法读取预设，请重新选择部件。",
    "Custom: edit values in mm and degrees.": "自定义参数，长度用毫米，角度用度。",
    "Incomplete STL header.": "STL 文件头不完整。",
    "Empty or invalid binary STL.": "二进制 STL 文件为空或格式无效。",
    "Fusion could not create STL export options.": "Fusion 无法创建 STL 导出选项。",
    "This Fusion version does not expose STL unitType (May 2025 API). Update Fusion to guarantee millimeter output.": "当前 Fusion 版本不支持设置 STL 输出单位。请更新 Fusion 后再导出。",
    "Fusion STL export returned False.": "Fusion 未能导出 STL 文件。",
    "Unsupported STL unit type: ": "不支持的 STL 单位：",
    "Open a Fusion Design first.": "请先打开 Fusion 设计文件。",
    "Could not create export options.": "无法创建导出选项。",
    "Non-finite preset value.": "预设参数包含无效数值。",
    "Could not read Fusion preset: ": "无法读取 Fusion 预设：",
    "Custom values must be positive finite numbers.": "自定义参数必须为有限正数。",
    "Normal deviation must be <= 180 degrees; aspect ratio must be >= 1.": "法线偏差不能超过 180 度，长宽比不能小于 1。",
    "Select at least one component occurrence in the Browser or graphics window.": "请在浏览器或绘图区至少选择一个部件实例。",
    "No visible solid or mesh bodies were found. Sketches cannot be exported as STL.": "没有找到可见实体或网格。草图无法导出为 STL。",
    "Selected occurrences: ": "已选部件实例：",
    "Hidden branches skipped: ": "跳过的隐藏分支：",
    "Empty or sketch-only leaves skipped: ": "跳过的空部件或纯草图部件：",
    "Parent containers expanded: ": "已展开的父级装配：",
    "Uninspectable branches skipped: ": "跳过的无法读取的分支：",
    "A hidden selected parent suppresses its entire descendant branch, even when a child light bulb is on.": "父部件隐藏时，其下的所有子部件都会跳过，即使子部件的灯泡已打开。",
    "Select output folder for STL files": "选择 STL 输出文件夹",
    "Output folder does not exist.": "输出文件夹不存在。",
    "(unknown occurrence)": "（未知部件实例）",
    "Exported: ": "成功导出：",
    " visible component instances": " 个可见部件实例",
    "Failed: ": "失败：",
    "Folder: ": "输出文件夹：",
    "Failed components:": "导出失败的部件：",
    "Additional failures: ": "其他失败数量：",
    "SUCCESS": "导出成功",
    "FAILED": "导出失败",
    " triangles": " 个三角面",
    "Full report: ": "完整报告：",
    "Could not write report: ": "无法写入报告：",
    "STL files were exported, but the output folder could not be opened:": "STL 文件已导出，但无法打开输出文件夹："
}
_OPTION_KEYS = {_ZH[key]: key for key in (*UNIT_ENUM_NAMES, 'High', 'Medium', 'Low', 'Custom')}


def _uses_chinese(app):
    try:
        language = app.preferences.generalPreferences.userLanguage
        languages = adsk.core.UserLanguages
        return language in (languages.ChinesePRCLanguage,
                            getattr(languages, 'ChineseTaiwanLanguage', -1))
    except (AttributeError, RuntimeError):
        return False


def _tr(text):
    return _ZH.get(text, text) if _chinese else text


def _option_key(label):
    return _OPTION_KEYS.get(label, label)


def safe_name(name):
    # Valid Windows/macOS basename, including DOS reserved device names.
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', str(name)).strip(' .')
    name = name[:100].rstrip(' .') or 'Component'
    if re.match(r'(?i)^(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\.|$)', name):
        name = '_' + name
    return name


def safe_stl_basename(value):
    """Sanitize a custom base name; accept an optional trailing .stl extension."""
    name = str(value or '').strip()
    if name.lower().endswith('.stl'):
        name = name[:-4]
    return safe_name(name)


def safe_suffix(value):
    """Return a safe optional filename suffix; blank means no suffix."""
    suffix = str(value or '').strip()
    if suffix.lower().endswith('.stl'):
        suffix = suffix[:-4]
    suffix = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', suffix)
    suffix = suffix.strip(' .')
    # The plugin inserts one underscore between the component name and suffix.
    suffix = suffix.lstrip('_')
    return suffix[:60].rstrip(' .')


def unique_filename(name, suffix_value, taken, folder=None):
    """Return a collision-free STL filename without overwriting existing files."""
    base = safe_stl_basename(name)
    suffix_text = safe_suffix(suffix_value)
    if suffix_text:
        base = base + '_' + suffix_text
    i = 1
    while True:
        collision_suffix = '' if i == 1 else '_%03d' % i
        filename = base + collision_suffix + '.stl'
        path_exists = bool(folder and os.path.lexists(os.path.join(folder, filename)))
        if filename.casefold() not in taken and not path_exists:
            taken.add(filename.casefold())
            return filename
        i += 1


def unique_path(folder, name, suffix_value, taken):
    return os.path.join(folder, unique_filename(name, suffix_value, taken, folder))


def binary_triangle_count(path):
    with open(path, 'rb') as stream:
        header = stream.read(84)
    if len(header) != 84:
        raise ValueError(_tr('Incomplete STL header.'))
    count = struct.unpack('<I', header[80:84])[0]
    if not count or os.path.getsize(path) != 84 + 50 * count:
        raise ValueError(_tr('Empty or invalid binary STL.'))
    return count


def _triangle_data(manager, body, is_mesh, refinement, custom):
    """Get local coordinates in cm. A BRep STL export can pull in unrelated meshes."""
    local = body.nativeObject or body
    if is_mesh:
        mesh = local.mesh
        if not mesh.quadCount and not mesh.polygonCount:
            return mesh.nodeCoordinatesAsDouble, mesh.triangleNodeIndices
        mesh = local.displayMesh  # Fusion triangulates quads and n-gons.
    else:
        calc = local.meshManager.createMeshCalculator()
        opts = manager.createSTLExportOptions(body)
        opts.meshRefinement = _mesh_mode(DEFAULT_REFINEMENT if refinement == 'Custom' else refinement)
        # Fusion builds returning 15 for Medium also interpret the calculator's
        # angle in degrees. Supplying radians on those builds over-refines curves.
        degrees = opts.normalDeviation > math.pi
        if refinement == 'Custom':
            surface, normal, edge, aspect = custom
            calc.surfaceTolerance = surface / 10.0
            calc.maxNormalDeviation = normal if degrees else math.radians(normal)
            calc.maxSideLength = edge / 10.0
        else:
            calc.surfaceTolerance = opts.surfaceDeviation / (10.0 if degrees else 1.0)
            calc.maxNormalDeviation = opts.normalDeviation
            calc.maxSideLength = opts.maximumEdgeLength / (10.0 if degrees else 1.0)
            aspect = opts.aspectRatio
        calc.maxAspectRatio = aspect
        mesh = calc.calculate()
    return mesh.nodeCoordinatesAsDouble, mesh.nodeIndices


def _write_triangles(stream, coords, indices, matrix, scale):
    """Stream little-endian binary STL records. Reject damaged or empty bodies."""
    if not indices or len(indices) % 3 or len(coords) % 3:
        raise ValueError(_tr('Empty or invalid binary STL.'))
    m = matrix.asArray() if matrix else None
    reverse = bool(matrix and matrix.determinant < 0)

    def point(i):
        if i < 0 or 3 * i + 2 >= len(coords):
            raise ValueError(_tr('Empty or invalid binary STL.'))
        x, y, z = coords[3*i:3*i+3]
        if m:
            x, y, z = (m[0]*x + m[1]*y + m[2]*z + m[3],
                       m[4]*x + m[5]*y + m[6]*z + m[7],
                       m[8]*x + m[9]*y + m[10]*z + m[11])
        return x*scale, y*scale, z*scale

    record = struct.Struct('<12fH')
    count = 0
    for offset in range(0, len(indices), 3):
        a, b, c = (point(i) for i in indices[offset:offset+3])
        if reverse:
            b, c = c, b
        ux, uy, uz = b[0]-a[0], b[1]-a[1], b[2]-a[2]
        vx, vy, vz = c[0]-a[0], c[1]-a[1], c[2]-a[2]
        x, y, z = uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx
        length = math.hypot(x, y, z)
        if not math.isfinite(length):
            raise ValueError(_tr('Empty or invalid binary STL.'))
        if length:
            stream.write(record.pack(x/length, y/length, z/length, *a, *b, *c, 0))
            count += 1
    if not count:
        raise ValueError(_tr('Empty or invalid binary STL.'))
    return count


def _write_visible_geometry(manager, target, path, refinement, custom, unit_type):
    """Build only the reviewed bodies, preserving each part's position in its parent."""
    factors = {'Millimeter': 10.0, 'Centimeter': 1.0, 'Meter': 0.01,
               'Inch': 1.0/2.54, 'Foot': 1.0/30.48}
    scale = factors[_unit_name(unit_type)]
    inverse = None
    count = 0
    with open(path, 'xb') as stream:
        stream.write(b'Batch Component STL Export'.ljust(84, b'\0'))
        for part in target.parts:
            matrix = None
            if _occurrence_key(part.occurrence) != target.key:
                if inverse is None:
                    inverse = target.occurrence.transform2.copy()
                    if not inverse.invert():
                        raise ValueError(_tr('Cannot position assembly geometry.'))
                matrix = part.occurrence.transform2.copy()
                if not matrix.transformBy(inverse):
                    raise ValueError(_tr('Cannot position assembly geometry.'))
            for bodies, is_mesh in ((part.solids, False), (part.meshes, True)):
                for body in bodies:
                    coords, indices = _triangle_data(manager, body, is_mesh, refinement, custom)
                    count += _write_triangles(stream, coords, indices, matrix, scale)
        stream.seek(80)
        stream.write(struct.pack('<I', count))


def _native_leaf_stl(manager, occ, temp_path, refinement, custom, unit_type):
    options = manager.createSTLExportOptions(occ, temp_path)
    if not options:
        raise RuntimeError(_tr('Fusion could not create STL export options.'))
    options.sendToPrintUtility = False
    options.isBinaryFormat = True
    options.isOneFilePerBody = False
    if not hasattr(options, 'unitType'):
        raise RuntimeError(_tr('This Fusion version does not expose STL unitType (May 2025 API). Update Fusion to guarantee millimeter output.'))
    options.unitType = unit_type
    options.meshRefinement = _mesh_mode(refinement if refinement != 'Custom' else DEFAULT_REFINEMENT)
    if refinement == 'Custom':
        surface_mm, normal_deg, edge_mm, ratio = custom
        # Fusion's internal length unit is cm and angle is radians.
        options.surfaceDeviation = surface_mm / 10.0
        options.normalDeviation = math.radians(normal_deg)
        options.maximumEdgeLength = edge_mm / 10.0
        options.aspectRatio = ratio
    if not manager.execute(options):
        raise RuntimeError(_tr('Fusion STL export returned False.'))


def export_one(manager, target, folder, taken, refinement, custom, unit_type, filename_suffix, filename_base=None):
    occ = target.occurrence
    # Keep incomplete results in staging. Never retry a failed subset as an assembly.
    with tempfile.TemporaryDirectory(prefix='.batch_stl_', dir=folder) as stage:
        temp_path = os.path.join(stage, 'component.stl')
        if len(target.parts) == 1 and target.parts[0].native_leaf and target.parts[0].occurrence is occ:
            _native_leaf_stl(manager, occ, temp_path, refinement, custom, unit_type)
        else:
            _write_visible_geometry(manager, target, temp_path, refinement, custom, unit_type)
        count = binary_triangle_count(temp_path)
        # Exclusive creation avoids overwriting even if another process creates
        # the name while Fusion is tessellating. Delete only our own partial copy.
        while True:
            final_path = unique_path(folder, filename_base or occ.component.name, filename_suffix, taken)
            try:
                dest = open(final_path, 'xb')
                break
            except FileExistsError:
                continue
        try:
            import shutil
            with dest, open(temp_path, 'rb') as source:
                shutil.copyfileobj(source, dest)
        except Exception:
            try:
                os.remove(final_path)
            except OSError:
                pass
            raise
        return final_path, count


def _mesh_mode(name):
    modes = adsk.fusion.MeshRefinementSettings
    return {'Low': modes.MeshRefinementLow, 'Medium': modes.MeshRefinementMedium,
            'High': modes.MeshRefinementHigh}[name]


def _unit_value(name):
    """Map the native 3D Print unit label to Fusion's DistanceUnits enum."""
    if name not in UNIT_ENUM_NAMES:
        raise ValueError(_tr('Unsupported STL unit type: ') + str(name))
    return getattr(adsk.fusion.DistanceUnits, UNIT_ENUM_NAMES[name])


def _unit_name(value):
    for name in UNIT_ENUM_NAMES:
        if value == _unit_value(name):
            return name
    return None


def _default_unit_name():
    """Read STLExportOptions' native default, which follows the active design units."""
    try:
        design = adsk.fusion.Design.cast(APP.activeProduct)
        if not design:
            return 'Millimeter'
        options = design.exportManager.createSTLExportOptions(design.rootComponent)
        if options and hasattr(options, 'unitType'):
            return _unit_name(options.unitType) or 'Millimeter'
    except Exception:
        pass
    return 'Millimeter'


def _unit_selection(inputs):
    return _option_key(inputs.itemById('unit_type').selectedItem.name)


def _refinement_inputs(inputs):
    return inputs.itemById('refinement_settings').children


def _read_preset(inputs, name):
    # Creating options does not tessellate or write a file. No execute here.
    design = adsk.fusion.Design.cast(APP.activeProduct)
    if not design:
        raise RuntimeError(_tr('Open a Fusion Design first.'))
    manager = design.exportManager
    selection = inputs.itemById('components')
    candidates = []
    if selection.selectionCount:
        occ = adsk.fusion.Occurrence.cast(selection.selection(0).entity)
        if occ and occ.isValid:
            candidates.append(occ)
    candidates.append(design.rootComponent)
    last_error = None
    for geometry in candidates:
        try:
            options = manager.createSTLExportOptions(geometry)
            if not options:
                raise RuntimeError(_tr('Could not create export options.'))
            options.meshRefinement = _mesh_mode(name)
            # On the user's current Fusion build, STLExportOptions readback already
            # matches the 3D Print dialog's mm / degree values. Do not apply a second
            # conversion here; the API documentation and runtime behavior differ.
            values = (options.surfaceDeviation, options.normalDeviation,
                      options.maximumEdgeLength, options.aspectRatio)
            if not all(math.isfinite(v) for v in values):
                raise ValueError(_tr('Non-finite preset value.'))
            return values
        except Exception as exc:
            last_error = exc
    raise RuntimeError(_tr('Could not read Fusion preset: ') + str(last_error))


def _show_refinement(inputs, name):
    fields = _refinement_inputs(inputs)
    status = fields.itemById('preset_status')
    if name == 'Custom':
        # Start with the currently displayed preset; do not replace it with constants.
        for k in CUSTOM_FIELDS:
            field = fields.itemById(k)
            field.isReadOnly = False
            if field.value == _tr('Unavailable'):
                field.value = ''
        status.formattedText = '<div style="margin:0 0 0 -10px; padding:0; text-align:left;">' + _tr('Custom: edit values in mm and degrees.') + '</div>'
        return
    try:
        values = _read_preset(inputs, name)
        display = [format(v, '.15g') for v in values]
        message = _tr('Native Fusion preset (read-only).')
    except Exception:
        display = [_tr('Unavailable')] * len(CUSTOM_FIELDS)
        message = _tr('Preset unavailable; select a component to retry.')
    for k, value in zip(CUSTOM_FIELDS, display):
        field = fields.itemById(k)
        field.isReadOnly = True
        field.value = value
    status.formattedText = '<div style="margin:0 0 0 -10px; padding:0; text-align:left;">' + message + '</div>'


def _custom_values(inputs):
    fields = _refinement_inputs(inputs)
    vals = tuple(float(fields.itemById(k).value.strip()) for k in CUSTOM_FIELDS)
    if not all(math.isfinite(v) and v > 0 for v in vals):
        raise ValueError(_tr('Custom values must be positive finite numbers.'))
    if vals[1] > 180 or vals[3] < 1:
        raise ValueError(_tr('Normal deviation must be <= 180 degrees; aspect ratio must be >= 1.'))
    return vals


def _refinement(inputs):
    return _option_key(_refinement_inputs(inputs).itemById('refinement').selectedItem.name)


def _show_error(message):
    if UI:
        UI.messageBox(message, CMD_NAME)


def _selected_occurrences(selection):
    """Return unique valid Occurrences explicitly selected in the command."""
    roots = []
    seen = set()
    for i in range(selection.selectionCount):
        occ = adsk.fusion.Occurrence.cast(selection.selection(i).entity)
        if not occ or not occ.isValid:
            continue
        key = _occurrence_key(occ)
        if key not in seen:
            seen.add(key)
            roots.append(occ)
    return roots


def _occurrence_key(occ):
    """Stable per-instance key; fullPathName distinguishes repeated component instances."""
    try:
        path = occ.fullPathName
        if path:
            return str(path)
    except Exception:
        pass
    try:
        token = occ.entityToken
        if token:
            return str(token)
    except Exception:
        pass
    return str(id(occ))


def _is_occurrence_visible(occ):
    """Use Fusion's effective visibility, including hidden ancestor occurrences."""
    try:
        return bool(occ.isVisible)
    except Exception:
        # Conservative compatibility fallback: require this occurrence and every
        # assembly-context ancestor to have its Browser light bulb switched on.
        try:
            current = occ
            visited = set()
            while current:
                key = _occurrence_key(current)
                if key in visited:
                    return False
                visited.add(key)
                if not bool(current.isLightBulbOn):
                    return False
                current = current.assemblyContext
            return True
        except Exception:
            # Never export an occurrence if visibility cannot be established.
            return False


def _child_occurrences(occ):
    """Read direct child instances. Fail closed if Fusion cannot expose the hierarchy."""
    children = occ.childOccurrences
    return [children.item(i) for i in range(children.count)]


class _Geometry(NamedTuple):
    occurrence: object
    solids: tuple
    meshes: tuple
    native_leaf: bool


class _Target(NamedTuple):
    """One output file, with all geometry relative to its selected occurrence."""
    occurrence: object
    parts: tuple
    kind: str  # part, own or whole

    @property
    def key(self):
        return _occurrence_key(self.occurrence)

    @property
    def body_count(self):
        return sum(len(p.solids) + len(p.meshes) for p in self.parts)


def _outer_roots(selected):
    """Ignore a selected descendant even when it was picked before its ancestor."""
    selected_keys = {_occurrence_key(o) for o in selected}
    for occ in selected:
        parent = getattr(occ, 'assemblyContext', None)
        while parent:
            if _occurrence_key(parent) in selected_keys:
                break
            parent = parent.assemblyContext
        else:
            yield occ


def _resolve_visible_export_targets(selected_roots, whole=False):
    """Walk each visible branch once. Each direct body belongs to exactly one file."""
    targets = []
    visited = set()
    stats = {
        'selected_roots': len(selected_roots),
        'hidden_branches': 0,
        'container_occurrences': 0,
        'empty_occurrences': 0,
        'uninspectable_branches': 0,
        'duplicate_occurrences': 0,
    }

    def visit(occ, group):
        if not occ or not occ.isValid:
            stats['uninspectable_branches'] += 1
            return
        key = _occurrence_key(occ)
        if key in visited:
            stats['duplicate_occurrences'] += 1
            return
        visited.add(key)
        if not _is_occurrence_visible(occ):
            stats['hidden_branches'] += 1
            return

        try:
            children = _child_occurrences(occ)
            bodies = tuple(occ.bRepBodies)
            meshes = tuple(getattr(occ, 'meshBodies', ()))
            solids = tuple(b for b in bodies if b.isVisible and b.isSolid)
            visible_meshes = tuple(b for b in meshes if b.isVisible)
        except Exception:
            stats['uninspectable_branches'] += 1
            return

        if solids or visible_meshes:
            # Native occurrence export can include hidden descendants and mesh
            # siblings. Use it only for a leaf made entirely of visible solids.
            native_leaf = not children and not meshes and len(bodies) == len(solids)
            part = _Geometry(occ, solids, visible_meshes, native_leaf)
            if whole:
                group.append(part)
            else:
                targets.append(_Target(occ, (part,), 'own' if children else 'part'))
        elif not children:
            stats['empty_occurrences'] += 1

        if children:
            stats['container_occurrences'] += 1
            for child in children:
                visit(child, group)

    for root in _outer_roots(selected_roots):
        group = []
        skipped = stats['uninspectable_branches']
        visit(root, group)
        if whole and group and stats['uninspectable_branches'] == skipped:
            targets.append(_Target(root, tuple(group), 'whole'))

    return targets, stats


def _preview_filenames(occurrences, selection_count, custom_filename, suffix_value):
    """Build the exact visible-target filename list using the same collision rules as export.

    If an output folder was selected previously, account for files already in that folder.
    Otherwise account for duplicate names within this export batch; the final suffix number
    may change if the user later chooses a folder containing colliding files.
    """
    folder = _last_folder if _last_folder and os.path.isdir(_last_folder) else None
    taken = set()
    if folder:
        try:
            taken = {name.casefold() for name in os.listdir(folder)}
        except OSError:
            folder = None
            taken = set()

    use_custom_name = selection_count == 1 and len(occurrences) == 1
    names = []
    for occ in occurrences:
        base = custom_filename if use_custom_name and str(custom_filename or '').strip() else occ.component.name
        names.append(unique_filename(base, suffix_value, taken, folder))
    return names


class _ExportList:
    """One command session. Keep exclusions by assembly path, never by filename."""
    def __init__(self):
        self.keys = []
        self.whole = False
        self._exclusions = {False: set(), True: set()}
        self.excluded = self._exclusions[False]
        self.owner = None
        self.revision = 0
        self.last_view = None
        self.payload = ''
        self.valid = False
        self.refreshing = False

    def refresh(self, inputs, push=True, reset=False):
        if self.refreshing:
            return self.valid
        self.refreshing = True
        try:
            self.roots = _selected_occurrences(inputs.itemById('components'))
            self.whole = inputs.itemById('whole_assembly').value
            self.excluded = self._exclusions[self.whole]
            if not self.roots:
                for excluded in self._exclusions.values():
                    excluded.clear()
            candidates, self.stats = _resolve_visible_export_targets(self.roots, self.whole)
            self.keys = [target.key for target in candidates]
            self.excluded.intersection_update(self.keys)
            self.targets = [o for k, o in zip(self.keys, candidates) if k not in self.excluded]
            output = inputs.itemById('output').children
            filename = output.itemById('custom_filename')
            single = len(self.targets) == 1
            if filename.isEnabled != single:
                filename.isEnabled = single
            if single:
                key = (self.whole, self.targets[0].key)
                if self.owner != key:
                    self.owner = key
                    filename.value = self.targets[0].occurrence.component.name
            else:
                self.owner = None
                if filename.value:
                    filename.value = ''

            suffix = output.itemById('filename_suffix').value
            occurrences = [target.occurrence for target in self.targets]
            names = iter(_preview_filenames(occurrences, len(occurrences), filename.value, suffix))
            rows = []
            for target in candidates:
                name = target.occurrence.component.name
                file = None if target.key in self.excluded else next(names)
                rows.append([target.key, name, file, target.kind, target.body_count])
            valid = bool(self.targets)
            if valid and _refinement(inputs) == 'Custom':
                try:
                    _custom_values(inputs)
                except ValueError:
                    valid = False
            self.valid = valid
            view = (rows, valid, self.whole)
            changed = self.last_view != view
            if changed:
                self.revision += 1
                self.last_view = view
                self.payload = json.dumps(dict(revision=self.revision, rows=rows, valid=valid, whole=self.whole),
                                          ensure_ascii=False, separators=(',', ':'))
            if push and (changed or reset):
                try:
                    # A new selection can recover a lost bridge response even if
                    # its resolved export list is identical to the previous one.
                    action = 'reset_selection' if reset else 'list_state'
                    output.itemById('export_button').sendInfoToHTML(action, self.payload)
                except Exception:
                    # The browser also fetches the current snapshot on page load.
                    self.last_view = None
            return valid
        finally:
            self.refreshing = False

    def update(self, excluded):
        if not isinstance(excluded, list) or any(type(i) is not int or not 0 <= i < len(self.keys)
                                                 for i in excluded):
            raise ValueError('Invalid selection')
        self.excluded.clear()
        self.excluded.update(self.keys[i] for i in excluded)


class _Changed(adsk.core.InputChangedEventHandler):
    def __init__(self, command, exporter):
        super().__init__()
        self.command = command
        self.exporter = exporter
        self.updating = False

    def notify(self, args):
        key = args.input.id
        if self.updating or key not in ('refinement_settings', 'output', 'refinement', 'components', 'whole_assembly', 'custom_filename', 'filename_suffix', *CUSTOM_FIELDS):
            return
        try:
            inputs = self.command.commandInputs
            self.updating = True
            if key in ('refinement_settings', 'output'):
                _apply_panel_layout(self.command)
                return
            if key == 'refinement' or (key == 'components' and _refinement(inputs) != 'Custom'):
                _show_refinement(inputs, _refinement(inputs))
            self.exporter.items.refresh(inputs, reset=key == 'components' and not self.exporter.busy)
        except Exception:
            _show_error(traceback.format_exc())
        finally:
            self.updating = False


class _Validate(adsk.core.ValidateInputsEventHandler):
    def __init__(self, exporter):
        super().__init__()
        self.exporter = exporter

    def notify(self, args):
        try:
            args.areInputsValid = self.exporter.items.refresh(self.exporter.command.commandInputs)
        except Exception:
            args.areInputsValid = False


def _open_output_folder(folder):
    """Open the completed export directory in the platform file manager."""
    folder = os.path.normpath(folder)
    if os.name == 'nt':
        os.startfile(folder)
    elif sys.platform == 'darwin':
        subprocess.Popen(['open', folder])
    else:
        subprocess.Popen(['xdg-open', folder])


def _perform_export(command, items):
    """Run the folder-picker and export workflow without terminating the command panel."""
    global _last_folder
    design = adsk.fusion.Design.cast(APP.activeProduct)
    if not design:
        _show_error(_tr('Open a Fusion Design first.'))
        return False

    inputs = command.commandInputs
    selected_roots = items.roots
    targets, visibility_stats = items.targets, items.stats
    if not targets or not items.valid:
        return False

    refinement = _refinement(inputs)
    custom = _custom_values(inputs) if refinement == 'Custom' else None
    unit_type = _unit_value(_unit_selection(inputs))
    output_inputs = inputs.itemById('output').children
    filename_suffix = output_inputs.itemById('filename_suffix').value
    open_after_export = output_inputs.itemById('open_folder_after_export').value

    custom_filename = None
    if len(targets) == 1:
        custom_filename = output_inputs.itemById('custom_filename').value.strip() or targets[0].occurrence.component.name

    dialog = UI.createFolderDialog()
    dialog.title = _tr('Select output folder for STL files')
    if _last_folder and os.path.isdir(_last_folder):
        dialog.initialDirectory = _last_folder

    # This is a modal FolderDialog opened from the in-panel HTML button event.
    # Cancelling it simply returns here; the Fusion command panel remains active.
    if dialog.showDialog() != adsk.core.DialogResults.DialogOK:
        return False

    folder = dialog.folder
    if not os.path.isdir(folder):
        raise ValueError(_tr('Output folder does not exist.'))
    _last_folder = folder
    taken = {n.casefold() for n in os.listdir(folder)}
    successes = []
    failures = []
    manager = design.exportManager
    for target in targets:
        occ = target.occurrence
        label = _tr('(unknown occurrence)')
        try:
            label = occ.fullPathName
            filename_base = custom_filename if custom_filename is not None else occ.component.name
            path, triangles = export_one(manager, target, folder, taken, refinement, custom, unit_type, filename_suffix, filename_base)
            successes.append((label, os.path.basename(path), triangles))
        except Exception as exc:
            failures.append((label, str(exc)))

    lines = [f'{_tr("Exported: ")}{len(successes)} / {len(targets)}{_tr(" visible component instances")}',
             f'{_tr("Failed: ")}{len(failures)}',
             f'{_tr("Selected occurrences: ")}{len(selected_roots)}',
             f'{_tr("Parent containers expanded: ")}{visibility_stats["container_occurrences"]}',
             f'{_tr("Empty or sketch-only leaves skipped: ")}{visibility_stats["empty_occurrences"]}',
             f'{_tr("Hidden branches skipped: ")}{visibility_stats["hidden_branches"]}',
             f'{_tr("Uninspectable branches skipped: ")}{visibility_stats["uninspectable_branches"]}',
             _tr('Excluded from export: ') + str(len(items.excluded)),
             _tr('Mode: ') + _tr('Whole assemblies' if items.whole else 'Separate components'),
             '', _tr('Folder: ') + folder]
    if failures:
        lines.extend(['', _tr('Failed components:')])
        lines.extend(f'{label}: {err}' for label, err in failures[:8])
        if len(failures) > 8:
            lines.append(_tr('Additional failures: ') + str(len(failures) - 8))
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', prefix='BatchSTL_report_', suffix='.txt', dir=folder, delete=False) as report:
                report.write('\n'.join(lines[:9] + ['', _tr('SUCCESS')] +
                    [f'{a} -> {b} ({c}{_tr(" triangles")})' for a, b, c in successes] +
                    ['', _tr('FAILED')] + [f'{a}: {b}' for a, b in failures]))
                report_path = report.name
            lines.extend(['', _tr('Full report: ') + report_path])
        except OSError as exc:
            lines.extend(['', _tr('Could not write report: ') + str(exc)])

    UI.messageBox('\n'.join(lines), CMD_NAME)

    # Open the folder only after the result dialog is dismissed, and only if at
    # least one STL was successfully written.
    if open_after_export and successes:
        try:
            _open_output_folder(folder)
        except Exception as exc:
            _show_error(f'{_tr("STL files were exported, but the output folder could not be opened:")}\n' + str(exc))
    return bool(successes)


class _HTMLExport(adsk.core.HTMLEventHandler):
    def __init__(self, command):
        super().__init__()
        self.command = command
        self.items = _ExportList()
        self.busy = False

    def notify(self, args):
        event = adsk.core.HTMLEventArgs.cast(args)
        if self.busy:
            event.returnData = 'BUSY'
            return
        if event.browserCommandInput and event.browserCommandInput.id != 'export_button':
            return
        self.busy = True
        try:
            inputs = self.command.commandInputs
            self.items.refresh(inputs, push=False)
            if event.action in ('set_excluded', 'export_selected'):
                request = json.loads(event.data)
                # Never apply positions from a previous selection or export stale rows.
                if request.get('revision') != self.items.revision:
                    event.returnData = 'STALE'
                    return
                if event.action == 'set_excluded':
                    self.items.update(request['excluded'])
                elif self.items.valid:
                    _perform_export(self.command, self.items)
                self.items.refresh(inputs, push=False)
            event.returnData = self.items.payload
        except Exception:
            event.returnData = 'ERROR'
            _show_error(traceback.format_exc())
        finally:
            self.busy = False


class _Destroy(adsk.core.CommandEventHandler):
    def __init__(self, key):
        super().__init__()
        self.key = key

    def notify(self, args):
        _sessions.pop(self.key, None)


def _panel_layout(viewport_height, expanded=False):
    """Budget for native controls, checklist rows and the fixed export action."""
    if viewport_height <= 0:
        return 0, 3
    limit = round(viewport_height * PANEL_HEIGHT_RATIO)
    # Fusion can restore the top edge below the ViewCube on expansion.
    budget = min(limit, round(viewport_height * 0.78))
    # The browser contains its own header, a scrollable list and the export action.
    fixed = 420 + (190 if expanded else 0)
    rows = max(2, min(9, (budget - fixed) // 24))
    return limit, rows


def _browser_height(rows):
    return 84 + 24 * rows


def _viewport_height():
    try:
        return APP.activeViewport.height
    except Exception:
        return 0


def _apply_panel_layout(command, initial=False):
    viewport_height = _viewport_height()
    inputs = command.commandInputs
    group = inputs.itemById('refinement_settings')
    if initial:
        group.isExpanded = False
    limit, rows = _panel_layout(viewport_height, group.isExpanded)
    output = inputs.itemById('output')
    browser = output.children.itemById('export_button')
    size = _browser_height(rows)
    if size != browser.maximumHeight:
        browser.maximumHeight = size
    # Limit the compact list even on hosts that cache the initial browser size.
    if not initial and output.isExpanded:
        try:
            browser.sendInfoToHTML('list_height', str(size))
        except Exception:
            APP.log(traceback.format_exc())
    # Measured native controls including the dialog title and Close row.
    chrome = 317 + (187 if group.isExpanded else 0)
    height = min(limit, chrome + size) if output.isExpanded else 0
    if not command.setDialogSize(400, height) and limit:
        command.setDialogSize(400, limit)


class _FirstActivation(adsk.core.CommandEventHandler):
    """Reapply after Fusion restores saved dimensions, but respect later manual resizing."""
    def __init__(self):
        super().__init__()
        self.applied = False

    def notify(self, args):
        if not self.applied:
            self.applied = True
            try:
                _apply_panel_layout(args.command, initial=True)
            except Exception:
                APP.log(traceback.format_exc())


class _Created(adsk.core.CommandCreatedEventHandler):
    def __init__(self):
        super().__init__()

    def notify(self, args):
        try:
            cmd = args.command
            # Use an in-panel HTML action button so opening/cancelling the folder
            # dialog does not finish and close this command.
            cmd.isOKButtonVisible = False
            cmd.cancelButtonText = _tr('Close')
            cmd.isExecutedWhenPreEmpted = False
            inputs = cmd.commandInputs
            selection = inputs.addSelectionInput('components', _tr('Components'), _tr('Select component instances in the Browser or graphics window (not Bodies). Select visible components with solid or mesh bodies, or assemblies containing them.'))
            selection.addSelectionFilter('Occurrences')
            selection.setSelectionLimits(1, 0)
            # Current selections are used by default in Fusion. Leave that default.
            whole = inputs.addBoolValueInput(
                'whole_assembly', _tr('Export whole assemblies'), True, '', False)
            whole.tooltip = _tr("Off: separate the parent's own bodies and each child. On: one binary STL per selected assembly, including all visible descendants regardless of split-mode exclusions.")
            unit_dropdown = inputs.addDropDownCommandInput(
                'unit_type', _tr('Unit Type'), adsk.core.DropDownStyles.TextListDropDownStyle)
            default_unit = _default_unit_name()
            for unit_name in ('Centimeter', 'Millimeter', 'Meter', 'Inch', 'Foot'):
                unit_dropdown.listItems.add(_tr(unit_name), unit_name == default_unit, '')
            group = inputs.addGroupCommandInput('refinement_settings', _tr('Refinement Settings'))
            group.isExpanded = False
            fields = group.children
            dropdown = fields.addDropDownCommandInput('refinement', _tr('Refinement'), adsk.core.DropDownStyles.TextListDropDownStyle)
            for name in ('High', 'Medium', 'Low', 'Custom'):
                dropdown.listItems.add(_tr(name), name == DEFAULT_REFINEMENT, '')
            for key, label in zip(CUSTOM_FIELDS, (_tr('Surface Deviation (mm)'), _tr('Normal Deviation (deg)'), _tr('Maximum Edge Length (mm)'), _tr('Aspect Ratio'))):
                field = fields.addStringValueInput(key, label, '')
                field.isReadOnly = True
            # Keep the preset status inside Refinement Settings, immediately
            # after Aspect Ratio. A full-width, unlabeled textbox starts at the
            # same left content edge as the group's Aspect Ratio row.
            status = fields.addTextBoxCommandInput('preset_status', '', '', 1, True)
            status.isFullWidth = True
            _show_refinement(inputs, DEFAULT_REFINEMENT)
            output = inputs.addGroupCommandInput('output', _tr('Output'))
            output.isExpanded = True
            filename_input = output.children.addStringValueInput(
                'custom_filename', _tr('File Name'), '')
            filename_input.tooltip = _tr('Edit the name when exactly one item is checked. The suffix is added automatically.')
            suffix_input = output.children.addStringValueInput(
                'filename_suffix', _tr('Filename Suffix'), 'V1')
            suffix_input.tooltip = _tr('Appended to the file name, for example RobotHead_V1.stl. Always available. Leave blank to omit the suffix.')
            open_folder = output.children.addBoolValueInput(
                'open_folder_after_export', _tr('Open output folder after export'), True, '', False)
            open_folder.tooltip = _tr('Automatically open the selected output folder after at least one STL has been exported successfully.')

            # HTML button uses Fusion's blue accent. Unlike the command OK button,
            # it triggers an input event and leaves the command dialog open.
            html_path = Path(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                          'resources', 'export_button.html')).resolve().as_uri()
            if _chinese:
                html_path += '#zh-CN'
            rows = _panel_layout(_viewport_height())[1]
            export_button = output.children.addBrowserCommandInput(
                'export_button', '', html_path, _browser_height(2), _browser_height(rows))
            export_button.isFullWidth = True
            export_button.tooltip = _tr('Export selected components. Existing files are never overwritten.')
            exporter = _HTMLExport(cmd)
            exporter.items.refresh(inputs, push=False)

            try:
                _apply_panel_layout(cmd, initial=True)
            except Exception:
                APP.log(traceback.format_exc())

            key = id(cmd)
            handlers = [_Changed(cmd, exporter), _Validate(exporter), exporter, _Destroy(key), _FirstActivation()]
            _sessions[key] = handlers
            cmd.inputChanged.add(handlers[0])
            cmd.validateInputs.add(handlers[1])
            cmd.incomingFromHTML.add(handlers[2])
            cmd.destroy.add(handlers[3])
            cmd.activate.add(handlers[4])
        except Exception:
            _show_error(traceback.format_exc())


class _ComponentMenu(adsk.core.MarkingMenuEventHandler):
    """Extend the linear component menu without replacing Fusion's native commands."""
    def __init__(self, definition):
        super().__init__()
        self.definition = definition

    def notify(self, args):
        try:
            if UI.activeCommand != 'SelectCommand' or UI.activeWorkspace.id != WORKSPACE_ID:
                return
            if not any(adsk.fusion.Occurrence.cast(entity) for entity in args.selectedEntities):
                return
            menu = args.linearMarkingMenu
            if not menu:
                return
            controls = menu.controls
            if controls.itemById(CMD_ID):
                return
            if controls.itemById(MESH_COMMAND_ID):
                controls.addCommand(self.definition, MESH_COMMAND_ID, False)
            else:
                controls.addCommand(self.definition)
        except Exception:
            # Never interrupt a native context menu with a modal error dialog.
            APP.log(traceback.format_exc())


def _solid_panel(workspace, create=False):
    tab = workspace.toolbarTabs.itemById(SOLID_TAB_ID)
    if not tab:
        return None
    panels = tab.toolbarPanels
    panel = panels.itemById(SOLID_PANEL_ID)
    if create and not panel:
        if panels.itemById('SelectPanel'):
            panel = panels.add(SOLID_PANEL_ID, _tr('Export'), 'SelectPanel', True)
        else:
            panel = panels.add(SOLID_PANEL_ID, _tr('Export'))
    return panel


def _add_button(panel, definition):
    control = panel.controls.addCommand(definition)
    control.isPromotedByDefault = True
    control.isPromoted = True


def _remove_ui():
    global _menu_handler
    if _menu_handler:
        UI.markingMenuDisplaying.remove(_menu_handler)
        _menu_handler = None
    workspace = UI.workspaces.itemById(WORKSPACE_ID)
    if workspace:
        utilities = workspace.toolbarPanels.itemById(PANEL_ID)
        solid = _solid_panel(workspace)
        for panel in (utilities, solid):
            control = panel.controls.itemById(CMD_ID) if panel else None
            if control:
                control.deleteMe()
        if solid and solid.controls.count == 0:
            solid.deleteMe()
    definition = UI.commandDefinitions.itemById(CMD_ID)
    if definition:
        definition.deleteMe()
    _handlers.clear()


def run(context):
    global APP, UI, CMD_NAME, _chinese, _menu_handler
    try:
        APP = adsk.core.Application.get()
        UI = APP.userInterface
        _chinese = _uses_chinese(APP)
        CMD_NAME = _tr('Batch Component STL Export')
        _remove_ui()
        workspace = UI.workspaces.itemById(WORKSPACE_ID)
        panel = workspace.toolbarPanels.itemById(PANEL_ID) if workspace else None
        if not panel:
            raise RuntimeError(_tr('Design > Utilities > Add-Ins toolbar panel was not found.'))
        resources = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources')
        definition = UI.commandDefinitions.addButtonDefinition(CMD_ID, CMD_NAME, _tr('Export selected components to independent local STL files.'), resources)
        created = _Created()
        _handlers.append(created)
        definition.commandCreated.add(created)
        _add_button(panel, definition)
        # Some design environments omit SOLID. Keep the other entries available.
        try:
            solid = _solid_panel(workspace, create=True)
            if solid:
                _add_button(solid, definition)
        except Exception:
            APP.log(traceback.format_exc())
        _menu_handler = _ComponentMenu(definition)
        UI.markingMenuDisplaying.add(_menu_handler)
    except Exception:
        _show_error(traceback.format_exc())


def stop(context):
    try:
        if UI:
            _remove_ui()
    except Exception:
        _show_error(traceback.format_exc())
    finally:
        _sessions.clear()
        _handlers.clear()
