"""Regression checks that run without a Fusion installation."""
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as Obj
from unittest.mock import Mock, patch


def occurrence(name, *children, solid=False, visible=True):
    return Obj(fullPathName=name, component=Obj(name=name), isValid=True,
               isVisible=visible, meshBodies=[],
               bRepBodies=[Obj(isVisible=True, isSolid=True)] if solid else [],
               childOccurrences=Obj(count=len(children), item=children.__getitem__))


class ExportTests(unittest.TestCase):
    def setUp(self):
        cast = Obj(cast=lambda value: value)
        core = Obj(HTMLEventArgs=cast, DialogResults=Obj(DialogOK=1))
        for event in ('InputChanged', 'ValidateInputs', 'HTML', 'Command', 'CommandCreated'):
            setattr(core, event + 'EventHandler', object)
        fusion = Obj(Occurrence=cast, Design=cast, DistanceUnits=Obj(MillimeterDistanceUnits=1))
        with patch.dict(sys.modules, {'adsk': Obj(core=core, fusion=fusion),
                                      'adsk.core': core, 'adsk.fusion': fusion}):
            module = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'BatchComponentSTLExport.py'))
        self.resolve = module['_resolve_visible_export_targets']
        self.env = self.resolve.__globals__
        self.logo = occurrence('Logo')
        self.frame = occurrence('Frame', self.logo, solid=True)

    def test_language_and_option_keys(self):
        self.env['adsk'].core.UserLanguages = Obj(ChinesePRCLanguage=11, ChineseTaiwanLanguage=12)
        prefs = Obj(userLanguage=0)
        app = Obj(preferences=Obj(generalPreferences=prefs))
        for language, expected in [(11, True), (12, True), (3, False)]:
            prefs.userLanguage = language
            self.env['_chinese'] = self.env['_uses_chinese'](app)
            tr = self.env['_tr']
            self.assertEqual(tr('Components'), '部件' if expected else 'Components')
            for key in (*self.env['UNIT_ENUM_NAMES'], 'Low', 'Medium', 'High', 'Custom'):
                self.assertEqual(self.env['_option_key'](tr(key)), key)
        self.assertFalse(self.env['_uses_chinese'](Obj()))

    def test_preview_budget(self):
        layout = self.env['_panel_layout']
        for viewport in (480, 600, 720, 800, 842, 1080, 1440, 1600, 1920, 2160):
            limit, rows, _ = layout(viewport)
            self.assertAlmostEqual(limit, viewport * 0.96, delta=0.5)
            self.assertTrue(1 <= layout(viewport, True)[1] <= rows <= 9)
        self.assertEqual(layout(0), (0, 3, True))
        self.assertEqual(layout(842), (808, 9, True))
        self.assertEqual(layout(842, True), (808, 2, True))

    def test_fit_on_open_and_group_changes(self):
        viewport = Obj(height=842)
        self.env['APP'] = Obj(activeViewport=viewport)
        group = Obj(isExpanded=True, id='refinement_settings')
        preview = Obj(numRows=9)
        fields = dict(file_list_preview=preview, overwrite_notice=Obj(isVisible=True))
        output = Obj(isExpanded=True, children=Obj(itemById=fields.get))
        inputs = dict(refinement_settings=group, output=output)
        command = Mock(commandInputs=Obj(itemById=inputs.get))
        activate = self.env['_FirstActivation']()
        activate.notify(Obj(command=command))
        command.setDialogSize.assert_called_once_with(400, 0)
        self.assertFalse(group.isExpanded)
        changed = self.env['_Changed'](command, Mock())
        group.isExpanded = True
        changed.notify(Obj(input=group))
        self.assertEqual(preview.numRows, 2)
        activate.notify(Obj(command=command))
        self.assertTrue(group.isExpanded)
        group.isExpanded = False
        changed.notify(Obj(input=group))
        self.assertEqual(preview.numRows, 9)
        self.assertEqual(command.setDialogSize.call_count, 3)
        viewport.height = 480
        group.isExpanded = True
        changed.notify(Obj(input=group))
        command.setDialogSize.assert_called_with(400, 461)
        self.assertEqual(preview.numRows, 1)

    def test_native_auto_fit_fallback(self):
        self.env['APP'] = Obj(activeViewport=Obj(height=842))
        command = Mock()
        command.setDialogSize.side_effect = [False, True]
        self.env['_apply_panel_layout'](command)
        self.assertEqual([call.args for call in command.setDialogSize.call_args_list],
                         [(400, 0), (400, 808)])

    def test_body_takes_priority_regardless_of_logo_visibility(self):
        for self.logo.isVisible in (True, False):
            self.assertEqual(self.resolve([self.frame])[0], [self.frame])
            self.assertEqual(self.resolve([self.logo])[0], [])

    def test_recursive_visibility_and_duplicate_selections(self):
        mesh = occurrence('Mesh')
        mesh.meshBodies.append(Obj(isVisible=True))
        group = occurrence('Group', self.frame, self.logo, mesh, solid=True)
        group.bRepBodies[0].isVisible = False
        hidden = occurrence('Hidden', occurrence('Part', solid=True), visible=False)
        targets, stats = self.resolve([group, hidden, self.frame])
        self.assertEqual(targets, [self.frame, mesh])
        self.assertEqual(stats['empty_occurrences'], 1)
        self.assertEqual(stats['hidden_branches'], 1)

    def test_failure_cancel_reselect_retry(self):
        self.check_retry(False)

    def test_chinese_report_and_retry(self):
        self.check_retry(True)

    def check_retry(self, chinese):
        self.env['_chinese'] = chinese
        tr = self.env['_tr']
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        dialog = Obj(folder=temp.name, showDialog=Mock(side_effect=[1, 0, RuntimeError('dialog'), 1]))
        export = Mock(side_effect=[RuntimeError('invalid geometry'), ('Frame.stl', 100)])
        self.env.update(APP=Obj(activeProduct=Obj(exportManager=object())),
                        UI=Obj(createFolderDialog=lambda: dialog, messageBox=Mock()),
                        export_one=export, _show_refinement=Mock())
        button = Obj(id='export_button', isEnabled=False, sendInfoToHTML=Mock())
        preview = Obj(text='')
        fields = dict(refinement=Obj(selectedItem=Obj(name=tr('Medium'))))
        output = dict(export_button=button, file_list_preview=preview,
                      custom_filename=Obj(isEnabled=False, value=''),
                      filename_suffix=Obj(value=''), open_folder_after_export=Obj(value=False))
        selection = Obj(id='components', selectionCount=1, selection=lambda i: Obj(entity=selected))
        inputs = dict(components=selection, output=Obj(children=Obj(itemById=output.get)),
                      unit_type=Obj(selectedItem=Obj(name=tr('Millimeter'))),
                      refinement_settings=Obj(children=Obj(itemById=fields.get)))
        cmd = Obj(commandInputs=Obj(itemById=inputs.get), isValid=True)
        handler = self.env['_HTMLExport'](cmd)
        changed = self.env['_Changed'](cmd, handler)
        selected = self.frame
        changed.notify(Obj(input=selection))
        for result in ('NO_EXPORT', 'NO_EXPORT', 'ERROR', 'OK'):
            args = Obj(action='export_selected', browserCommandInput=button)
            button.isEnabled = False
            handler.notify(args)
            self.assertEqual(args.returnData, result)
            self.assertFalse(handler.busy)
            self.assertTrue(button.isEnabled)
            selected = self.logo
            changed.notify(Obj(input=selection))
            self.assertFalse(button.isEnabled)
            self.assertEqual(preview.text, '')
            selected = self.frame
            changed.notify(Obj(input=selection))
            self.assertTrue(button.isEnabled)
            self.assertEqual(preview.text, 'Frame.stl')
            button.sendInfoToHTML.assert_called_with('reset_export', '')
        self.assertEqual(export.call_count, 2)
        self.assertEqual(len(list(Path(temp.name).glob('BatchSTL_report_*.txt'))), 1)
        report = next(Path(temp.name).glob('BatchSTL_report_*.txt')).read_text(encoding='utf8')
        self.assertIn('导出失败' if chinese else 'FAILED', report)
        self.assertIn('Frame: invalid geometry', report)
