# Batch Component STL Export 1.2.3
import adsk.core
import adsk.fusion
import os
import math
import re
import struct
import tempfile
import traceback
import sys
import subprocess
from pathlib import Path

CMD_ID = 'Local_BatchComponentSTLExport_v1'
CMD_NAME = 'Batch Component STL Export'
PANEL_ID = 'SolidScriptsAddinsPanel'
WORKSPACE_ID = 'FusionSolidEnvironment'
APP = None
UI = None
_handlers = []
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
        raise ValueError('Incomplete STL header.')
    count = struct.unpack('<I', header[80:84])[0]
    if not count or os.path.getsize(path) != 84 + 50 * count:
        raise ValueError('Empty or invalid binary STL.')
    return count


def export_one(manager, occ, folder, taken, refinement, custom, unit_type, filename_suffix, filename_base=None):
    # Use the actual selected occurrence; never select or export individual bodies.
    # Stage in the output directory so an unsuccessful export leaves no final file.
    with tempfile.TemporaryDirectory(prefix='.batch_stl_', dir=folder) as stage:
        temp_path = os.path.join(stage, 'component.stl')
        options = manager.createSTLExportOptions(occ, temp_path)
        if not options:
            raise RuntimeError('Fusion could not create STL export options.')
        options.sendToPrintUtility = False
        options.isBinaryFormat = True
        options.isOneFilePerBody = False
        if not hasattr(options, 'unitType'):
            raise RuntimeError('This Fusion version does not expose STL unitType (May 2025 API). Update Fusion to guarantee millimeter output.')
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
            raise RuntimeError('Fusion STL export returned False.')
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
        raise ValueError('Unsupported STL unit type: ' + str(name))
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
    return inputs.itemById('unit_type').selectedItem.name


def _refinement_inputs(inputs):
    return inputs.itemById('refinement_settings').children


def _read_preset(inputs, name):
    # Creating options does not tessellate or write a file. No execute here.
    design = adsk.fusion.Design.cast(APP.activeProduct)
    if not design:
        raise RuntimeError('Open a Fusion Design first.')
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
                raise RuntimeError('Could not create export options.')
            options.meshRefinement = _mesh_mode(name)
            # On the user's current Fusion build, STLExportOptions readback already
            # matches the 3D Print dialog's mm / degree values. Do not apply a second
            # conversion here; the API documentation and runtime behavior differ.
            values = (options.surfaceDeviation, options.normalDeviation,
                      options.maximumEdgeLength, options.aspectRatio)
            if not all(math.isfinite(v) for v in values):
                raise ValueError('Non-finite preset value.')
            return values
        except Exception as exc:
            last_error = exc
    raise RuntimeError('Could not read Fusion preset: ' + str(last_error))


def _show_refinement(inputs, name):
    fields = _refinement_inputs(inputs)
    status = fields.itemById('preset_status')
    if name == 'Custom':
        # Start with the currently displayed preset; do not replace it with constants.
        for k in CUSTOM_FIELDS:
            field = fields.itemById(k)
            field.isReadOnly = False
            if field.value == 'Unavailable':
                field.value = ''
        status.formattedText = '<div style="margin:0 0 0 -10px; padding:0; text-align:left;">Custom: edit values in mm and degrees.</div>'
        return
    try:
        values = _read_preset(inputs, name)
        display = [format(v, '.15g') for v in values]
        message = 'Native Fusion preset (read-only).'
    except Exception:
        display = ['Unavailable'] * len(CUSTOM_FIELDS)
        message = 'Preset unavailable; select a component to retry.'
    for k, value in zip(CUSTOM_FIELDS, display):
        field = fields.itemById(k)
        field.isReadOnly = True
        field.value = value
    status.formattedText = '<div style="margin:0 0 0 -10px; padding:0; text-align:left;">' + message + '</div>'


def _custom_values(inputs):
    fields = _refinement_inputs(inputs)
    vals = tuple(float(fields.itemById(k).value.strip()) for k in CUSTOM_FIELDS)
    if not all(math.isfinite(v) and v > 0 for v in vals):
        raise ValueError('Custom values must be positive finite numbers.')
    if vals[1] > 180 or vals[3] < 1:
        raise ValueError('Normal deviation must be <= 180 degrees; aspect ratio must be >= 1.')
    return vals


def _refinement(inputs):
    return _refinement_inputs(inputs).itemById('refinement').selectedItem.name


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


def _has_visible_geometry(occ):
    """Check direct bodies in assembly context, without counting child geometry."""
    return (any(body.isVisible and body.isSolid for body in occ.bRepBodies)
            or any(body.isVisible for body in getattr(occ, 'meshBodies', ())))


def _resolve_visible_export_targets(selected_roots):
    """Stop at visible occurrences with geometry. Expand only empty containers."""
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

    def visit(occ):
        if not occ or not occ.isValid:
            stats['uninspectable_branches'] += 1
            return
        key = _occurrence_key(occ)
        if key in visited:
            stats['duplicate_occurrences'] += 1
            return
        visited.add(key)

        # isVisible includes assembly-context visibility. If a selected parent is
        # hidden, stop here: descendants must not be exported independently.
        if not _is_occurrence_visible(occ):
            stats['hidden_branches'] += 1
            return

        try:
            if _has_visible_geometry(occ):
                targets.append(occ)
                return
            children = _child_occurrences(occ)
        except Exception:
            # Do not export the parent as a fallback: that could include hidden
            # descendants, which would violate the visibility-only export rule.
            stats['uninspectable_branches'] += 1
            return

        if children:
            stats['container_occurrences'] += 1
            for child in children:
                visit(child)
        else:
            stats['empty_occurrences'] += 1

    for root in selected_roots:
        visit(root)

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


def _refresh_export_controls(inputs, reset_name=False):
    """Use the same resolved targets for renaming, preview and native button state."""
    selection = inputs.itemById('components')
    output = inputs.itemById('output').children
    button = output.itemById('export_button')
    valid = False
    try:
        targets, _ = _resolve_visible_export_targets(_selected_occurrences(selection))
        count = selection.selectionCount
        filename = output.itemById('custom_filename')
        can_customize = count == 1 and len(targets) == 1
        if can_customize and not filename.isEnabled:
            reset_name = True
        if filename.isEnabled != can_customize:
            filename.isEnabled = can_customize
        if can_customize and reset_name:
            filename.value = targets[0].component.name
        names = _preview_filenames(targets, count, filename.value,
                                   output.itemById('filename_suffix').value)
        preview = output.itemById('file_list_preview')
        text = '\n'.join(names)
        if preview.text != text:
            preview.text = text
        if targets and _refinement(inputs) == 'Custom':
            try:
                _custom_values(inputs)
            except ValueError:
                return False
        valid = bool(targets)
        return valid
    finally:
        if button.isEnabled != valid:
            button.isEnabled = valid


class _Changed(adsk.core.InputChangedEventHandler):
    def __init__(self, command, exporter):
        super().__init__()
        self.command = command
        self.exporter = exporter
        self.updating = False

    def notify(self, args):
        key = args.input.id
        if self.updating or key not in ('refinement_settings', 'output', 'refinement', 'components', 'custom_filename', 'filename_suffix', *CUSTOM_FIELDS):
            return
        try:
            inputs = self.command.commandInputs
            self.updating = True
            if key in ('refinement_settings', 'output'):
                _apply_panel_layout(self.command)
                return
            if key == 'refinement' or (key == 'components' and _refinement(inputs) != 'Custom'):
                _show_refinement(inputs, _refinement(inputs))
            _refresh_export_controls(inputs, reset_name=key == 'components')
            if key == 'components' and not self.exporter.busy:
                # Recover even if Fusion lost a previous HTML promise response.
                try:
                    inputs.itemById('output').children.itemById('export_button').sendInfoToHTML('reset_export', '')
                except Exception:
                    pass  # Browser may still be loading.
        except Exception:
            _show_error(traceback.format_exc())
        finally:
            self.updating = False


class _Validate(adsk.core.ValidateInputsEventHandler):
    def __init__(self, command):
        super().__init__()
        self.command = command

    def notify(self, args):
        try:
            args.areInputsValid = _refresh_export_controls(self.command.commandInputs)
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


def _perform_export(command):
    """Run the folder-picker and export workflow without terminating the command panel."""
    global _last_folder
    design = adsk.fusion.Design.cast(APP.activeProduct)
    if not design:
        _show_error('Open a Fusion Design first.')
        return False

    inputs = command.commandInputs
    selected = inputs.itemById('components')
    selected_roots = _selected_occurrences(selected)
    if not selected_roots:
        _show_error('Select at least one component occurrence in the Browser or graphics window.')
        return False

    occurrences, visibility_stats = _resolve_visible_export_targets(selected_roots)
    if not occurrences:
        message = (
            'No visible solid or mesh bodies were found. Sketches cannot be exported as STL.\n\n'
            f'Selected occurrences: {len(selected_roots)}\n'
            f'Hidden branches skipped: {visibility_stats["hidden_branches"]}\n'
            f'Empty or sketch-only leaves skipped: {visibility_stats["empty_occurrences"]}\n'
            f'Parent containers expanded: {visibility_stats["container_occurrences"]}\n'
            f'Uninspectable branches skipped: {visibility_stats["uninspectable_branches"]}\n\n'
            'A hidden selected parent suppresses its entire descendant branch, even when a child light bulb is on.'
        )
        UI.messageBox(message, CMD_NAME)
        return False

    refinement = _refinement(inputs)
    custom = _custom_values(inputs) if refinement == 'Custom' else None
    unit_type = _unit_value(_unit_selection(inputs))
    output_inputs = inputs.itemById('output').children
    filename_suffix = output_inputs.itemById('filename_suffix').value
    open_after_export = output_inputs.itemById('open_folder_after_export').value

    # Full filename override is available only when the user selected exactly one
    # occurrence and that selection resolves to exactly one export target.
    custom_filename = None
    if selected.selectionCount == 1 and len(occurrences) == 1:
        custom_filename = output_inputs.itemById('custom_filename').value.strip() or occurrences[0].component.name

    dialog = UI.createFolderDialog()
    dialog.title = 'Select output folder for STL files'
    if _last_folder and os.path.isdir(_last_folder):
        dialog.initialDirectory = _last_folder

    # This is a modal FolderDialog opened from the in-panel HTML button event.
    # Cancelling it simply returns here; the Fusion command panel remains active.
    if dialog.showDialog() != adsk.core.DialogResults.DialogOK:
        return False

    folder = dialog.folder
    if not os.path.isdir(folder):
        raise ValueError('Output folder does not exist.')
    _last_folder = folder
    taken = {n.casefold() for n in os.listdir(folder)}
    successes = []
    failures = []
    manager = design.exportManager
    for occ in occurrences:
        label = '(unknown occurrence)'
        try:
            label = occ.fullPathName
            filename_base = custom_filename if custom_filename is not None else occ.component.name
            path, triangles = export_one(manager, occ, folder, taken, refinement, custom, unit_type, filename_suffix, filename_base)
            successes.append((label, os.path.basename(path), triangles))
        except Exception as exc:
            failures.append((label, str(exc)))

    lines = [f'Exported: {len(successes)} / {len(occurrences)} visible component instances',
             f'Failed: {len(failures)}',
             f'Selected occurrences: {len(selected_roots)}',
             f'Parent containers expanded: {visibility_stats["container_occurrences"]}',
             f'Empty or sketch-only leaves skipped: {visibility_stats["empty_occurrences"]}',
             f'Hidden branches skipped: {visibility_stats["hidden_branches"]}',
             f'Uninspectable branches skipped: {visibility_stats["uninspectable_branches"]}',
             '', 'Folder: ' + folder]
    if failures:
        lines.extend(['', 'Failed components:'])
        lines.extend(f'{label}: {err}' for label, err in failures[:8])
        if len(failures) > 8:
            lines.append('Additional failures: ' + str(len(failures) - 8))
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', prefix='BatchSTL_report_', suffix='.txt', dir=folder, delete=False) as report:
                report.write('\n'.join(lines[:7] + ['', 'SUCCESS'] +
                    [f'{a} -> {b} ({c} triangles)' for a, b, c in successes] +
                    ['', 'FAILED'] + [f'{a}: {b}' for a, b in failures]))
                report_path = report.name
            lines.extend(['', 'Full report: ' + report_path])
        except OSError as exc:
            lines.extend(['', 'Could not write report: ' + str(exc)])

    UI.messageBox('\n'.join(lines), CMD_NAME)

    # Open the folder only after the result dialog is dismissed, and only if at
    # least one STL was successfully written.
    if open_after_export and successes:
        try:
            _open_output_folder(folder)
        except Exception as exc:
            _show_error('STL files were exported, but the output folder could not be opened:\n' + str(exc))
    return bool(successes)


class _HTMLExport(adsk.core.HTMLEventHandler):
    def __init__(self, command):
        super().__init__()
        self.command = command
        self.busy = False

    def notify(self, args):
        if self.busy:
            args.returnData = 'BUSY'
            return
        html_args = None
        started = False
        try:
            html_args = adsk.core.HTMLEventArgs.cast(args)
            if html_args.action != 'export_selected':
                return
            browser_input = html_args.browserCommandInput
            if browser_input and browser_input.id != 'export_button':
                return
            self.busy = True
            started = True
            result = _perform_export(self.command)
            # A non-empty response is required by Fusion's HTML bridge.
            html_args.returnData = 'OK' if result else 'NO_EXPORT'
        except Exception:
            if html_args:
                try:
                    html_args.returnData = 'ERROR'
                except Exception:
                    pass
            _show_error(traceback.format_exc())
        finally:
            if started:
                self.busy = False
                try:
                    _refresh_export_controls(self.command.commandInputs)
                except Exception:
                    # The command may have closed while the folder dialog was open.
                    if self.command.isValid:
                        APP.log(traceback.format_exc())


class _Destroy(adsk.core.CommandEventHandler):
    def __init__(self, key):
        super().__init__()
        self.key = key

    def notify(self, args):
        _sessions.pop(self.key, None)


def _panel_layout(viewport_height, expanded=False):
    """Budget for controls and preview rows. Let Fusion measure the native height."""
    if viewport_height <= 0:
        return 0, 3, True
    limit = round(viewport_height * PANEL_HEIGHT_RATIO)
    # Fusion can restore the top edge below the ViewCube on expansion.
    budget = min(limit, round(viewport_height * 0.78))
    # Estimates include the title, footer, action button and native row padding.
    fixed = 420 + (190 if expanded else 0)
    show_notice = budget >= fixed + 22
    if not show_notice:
        fixed -= 36
    rows = max(1, min(9, (budget - fixed) // 22))
    return limit, rows, show_notice


def _apply_panel_layout(command, initial=False):
    try:
        viewport_height = APP.activeViewport.height
    except Exception:
        viewport_height = 0
    inputs = command.commandInputs
    group = inputs.itemById('refinement_settings')
    if initial:
        group.isExpanded = False
    limit, rows, show_notice = _panel_layout(viewport_height, group.isExpanded)
    output = inputs.itemById('output')
    preview = output.children.itemById('file_list_preview')
    notice = output.children.itemById('overwrite_notice')
    if notice.isVisible != show_notice:
        notice.isVisible = show_notice
    if preview.numRows != rows:
        preview.numRows = rows
    # For very small windows even one row may not fit. Cap and allow scrolling.
    minimum = 406 + (190 if group.isExpanded else 0)
    height = limit if output.isExpanded and 0 < limit < minimum else 0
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
            cmd.cancelButtonText = 'Close'
            cmd.isExecutedWhenPreEmpted = False
            inputs = cmd.commandInputs
            selection = inputs.addSelectionInput('components', 'Components', 'Select component instances in the Browser or graphics window (not Bodies). Select visible components with solid or mesh bodies, or assemblies containing them.')
            selection.addSelectionFilter('Occurrences')
            selection.setSelectionLimits(1, 0)
            # Current selections are used by default in Fusion. Leave that default.
            inputs.addStringValueInput('format', 'Format', 'STL (Binary)').isReadOnly = True
            unit_dropdown = inputs.addDropDownCommandInput(
                'unit_type', 'Unit Type', adsk.core.DropDownStyles.TextListDropDownStyle)
            default_unit = _default_unit_name()
            for unit_name in ('Centimeter', 'Millimeter', 'Meter', 'Inch', 'Foot'):
                unit_dropdown.listItems.add(unit_name, unit_name == default_unit, '')
            group = inputs.addGroupCommandInput('refinement_settings', 'Refinement Settings')
            group.isExpanded = False
            fields = group.children
            dropdown = fields.addDropDownCommandInput('refinement', 'Refinement', adsk.core.DropDownStyles.TextListDropDownStyle)
            for name in ('High', 'Medium', 'Low', 'Custom'):
                dropdown.listItems.add(name, name == DEFAULT_REFINEMENT, '')
            for key, label in zip(CUSTOM_FIELDS, ('Surface Deviation (mm)', 'Normal Deviation (deg)', 'Maximum Edge Length (mm)', 'Aspect Ratio')):
                field = fields.addStringValueInput(key, label, '')
                field.isReadOnly = True
            # Keep the preset status inside Refinement Settings, immediately
            # after Aspect Ratio. A full-width, unlabeled textbox starts at the
            # same left content edge as the group's Aspect Ratio row.
            status = fields.addTextBoxCommandInput('preset_status', '', '', 1, True)
            status.isFullWidth = True
            _show_refinement(inputs, DEFAULT_REFINEMENT)
            output = inputs.addGroupCommandInput('output', 'Output')
            output.isExpanded = True
            filename_input = output.children.addStringValueInput(
                'custom_filename', 'File Name', '')
            filename_input.tooltip = 'Enabled only when exactly one component occurrence is selected. Enter the complete file name without .stl; an optional .stl extension is accepted. The suffix is appended afterward.'
            suffix_input = output.children.addStringValueInput(
                'filename_suffix', 'Filename Suffix', 'V1')
            suffix_input.tooltip = 'Appended to the file name, for example RobotHead_V1.stl. Always available. Leave blank to omit the suffix.'
            file_list = output.children.addTextBoxCommandInput(
                'file_list_preview', 'Files to be exported', '', 9, True)
            file_list.isFullWidth = True
            overwrite_notice = output.children.addTextBoxCommandInput(
                'overwrite_notice', '', 'Existing files are never overwritten.', 1, True)
            overwrite_notice.isFullWidth = True
            open_folder = output.children.addBoolValueInput(
                'open_folder_after_export', 'Open output folder after export', True, '', False)
            open_folder.tooltip = 'Automatically open the selected output folder after at least one STL has been exported successfully.'

            # HTML button uses Fusion's blue accent. Unlike the command OK button,
            # it triggers an input event and leaves the command dialog open.
            html_path = Path(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                          'resources', 'export_button.html')).resolve().as_uri()
            export_button = output.children.addBrowserCommandInput(
                'export_button', '', html_path, 50, 50)
            export_button.isFullWidth = True
            export_button.tooltip = 'Export selected components. Existing files are never overwritten.'
            _refresh_export_controls(inputs, reset_name=True)

            try:
                _apply_panel_layout(cmd, initial=True)
            except Exception:
                APP.log(traceback.format_exc())

            key = id(cmd)
            exporter = _HTMLExport(cmd)
            handlers = [_Changed(cmd, exporter), _Validate(cmd), exporter, _Destroy(key), _FirstActivation()]
            _sessions[key] = handlers
            cmd.inputChanged.add(handlers[0])
            cmd.validateInputs.add(handlers[1])
            cmd.incomingFromHTML.add(handlers[2])
            cmd.destroy.add(handlers[3])
            cmd.activate.add(handlers[4])
        except Exception:
            _show_error(traceback.format_exc())


def _panel():
    workspace = UI.workspaces.itemById(WORKSPACE_ID)
    return workspace.toolbarPanels.itemById(PANEL_ID) if workspace else None


def run(context):
    global APP, UI
    try:
        APP = adsk.core.Application.get()
        UI = APP.userInterface
        panel = _panel()
        if not panel:
            raise RuntimeError('Design > Utilities > Add-Ins toolbar panel was not found.')
        existing = panel.controls.itemById(CMD_ID)
        if existing:
            existing.deleteMe()
        definition = UI.commandDefinitions.itemById(CMD_ID)
        if definition:
            definition.deleteMe()
        _handlers.clear()
        resources = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources')
        definition = UI.commandDefinitions.addButtonDefinition(CMD_ID, CMD_NAME, 'Export selected components to independent local STL files.', resources)
        created = _Created()
        _handlers.append(created)
        definition.commandCreated.add(created)
        control = panel.controls.addCommand(definition)
        control.isPromotedByDefault = True
        control.isPromoted = True
    except Exception:
        _show_error(traceback.format_exc())


def stop(context):
    try:
        if UI:
            panel = _panel()
            control = panel.controls.itemById(CMD_ID) if panel else None
            if control:
                control.deleteMe()
            definition = UI.commandDefinitions.itemById(CMD_ID)
            if definition:
                definition.deleteMe()
    except Exception:
        _show_error(traceback.format_exc())
    finally:
        _sessions.clear()
        _handlers.clear()
