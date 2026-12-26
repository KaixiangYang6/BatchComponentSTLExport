"""Regression checks that run without a Fusion installation."""
import runpy
import json
import sys
import struct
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
        for event in ('InputChanged', 'ValidateInputs', 'HTML', 'Command', 'CommandCreated', 'MarkingMenu'):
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

    def test_component_menu_scope_position_and_duplicates(self):
        env = self.env
        ui = Obj(activeCommand='SelectCommand', activeWorkspace=Obj(id=env['WORKSPACE_ID']))
        env['UI'] = ui
        env['adsk'].fusion.Occurrence.cast = lambda e: e if hasattr(e, 'component') else None
        definition = Obj(id=env['CMD_ID'])
        handler = env['_ComponentMenu'](definition)
        native = {env['MESH_COMMAND_ID']: object()}
        controls = Obj(itemById=native.get, addCommand=Mock())
        args = Obj(selectedEntities=[], linearMarkingMenu=Obj(controls=controls))
        handler.notify(args)
        args.selectedEntities = [object()]
        handler.notify(args)
        args.selectedEntities = [self.frame]
        ui.activeCommand = 'Extrude'
        handler.notify(args)
        ui.activeCommand = 'SelectCommand'
        ui.activeWorkspace.id = 'OtherWorkspace'
        handler.notify(args)
        controls.addCommand.assert_not_called()
        ui.activeWorkspace.id = env['WORKSPACE_ID']
        handler.notify(args)
        native[definition.id] = object()
        handler.notify(args)
        controls.addCommand.assert_called_once_with(definition, env['MESH_COMMAND_ID'], False)
        native.clear()
        controls.addCommand.reset_mock()
        args.selectedEntities = [self.frame, self.logo]
        handler.notify(args)
        controls.addCommand.assert_called_once_with(definition)

    def test_solid_panel_placement_and_translation(self):
        env = self.env
        env['_chinese'] = True
        panels = Mock()
        existing = {'SelectPanel': object()}
        panels.itemById.side_effect = existing.get
        tab = Obj(toolbarPanels=panels)
        ws = Obj(toolbarTabs=Obj(itemById={'SolidTab': tab}.get))
        self.assertIsNone(env['_solid_panel'](ws))
        panels.add.assert_not_called()
        existing[env['SOLID_PANEL_ID']] = env['_solid_panel'](ws, create=True)
        env['_solid_panel'](ws, create=True)
        panels.add.assert_called_once_with(env['SOLID_PANEL_ID'], '导出', 'SelectPanel', True)
        ws.toolbarTabs.itemById = lambda key: None
        self.assertIsNone(env['_solid_panel'](ws, create=True))

    def test_preview_budget(self):
        layout = self.env['_panel_layout']
        for viewport in (480, 600, 720, 800, 842, 1080, 1440, 1600, 1920, 2160):
            limit, rows = layout(viewport)
            self.assertAlmostEqual(limit, viewport * 0.96, delta=0.5)
            self.assertTrue(1 <= layout(viewport, True)[1] <= rows <= 9)
        self.assertEqual(layout(0), (0, 3))
        self.assertEqual(layout(842), (808, 9))
        self.assertEqual(layout(842, True), (808, 2))

    def test_fit_on_open_and_group_changes(self):
        viewport = Obj(height=842)
        self.env['APP'] = Obj(activeViewport=viewport)
        group = Obj(isExpanded=True, id='refinement_settings')
        preview = Obj(minimumHeight=132, maximumHeight=300, sendInfoToHTML=Mock())
        fields = dict(export_button=preview)
        output = Obj(isExpanded=True, children=Obj(itemById=fields.get))
        inputs = dict(refinement_settings=group, output=output)
        command = Mock(commandInputs=Obj(itemById=inputs.get))
        activate = self.env['_FirstActivation']()
        activate.notify(Obj(command=command))
        command.setDialogSize.assert_called_once_with(400, 617)
        self.assertFalse(group.isExpanded)
        changed = self.env['_Changed'](command, Mock())
        group.isExpanded = True
        changed.notify(Obj(input=group))
        self.assertEqual(preview.maximumHeight, 132)
        preview.sendInfoToHTML.assert_called_with("list_height", "132")
        activate.notify(Obj(command=command))
        self.assertTrue(group.isExpanded)
        group.isExpanded = False
        changed.notify(Obj(input=group))
        self.assertEqual(preview.maximumHeight, 300)
        preview.sendInfoToHTML.assert_called_with("list_height", "300")
        self.assertEqual(command.setDialogSize.call_count, 3)
        viewport.height = 480
        group.isExpanded = True
        changed.notify(Obj(input=group))
        command.setDialogSize.assert_called_with(400, 461)
        self.assertEqual(preview.maximumHeight, 132)
        preview.sendInfoToHTML.assert_called_with("list_height", "132")

    def test_dialog_size_fallback(self):
        self.env['APP'] = Obj(activeViewport=Obj(height=842))
        fields = {'output': Mock(isExpanded=True), 'refinement_settings': Obj(isExpanded=False)}
        command = Mock(commandInputs=Obj(itemById=fields.get))
        command.setDialogSize.side_effect = [False, True]
        self.env['_apply_panel_layout'](command)
        self.assertEqual([call.args for call in command.setDialogSize.call_args_list],
                         [(400, 617), (400, 808)])

    def test_sketch_only_children_create_no_files(self):
        for self.logo.isVisible in (True, False):
            self.assertEqual([t.occurrence for t in self.resolve([self.frame])[0]], [self.frame])
            self.assertEqual(self.resolve([self.logo])[0], [])

    def test_recursive_visibility_and_duplicate_selections(self):
        mesh = occurrence('Mesh')
        mesh.meshBodies.append(Obj(isVisible=True))
        group = occurrence('Group', self.frame, self.logo, mesh, solid=True)
        group.bRepBodies[0].isVisible = False
        hidden = occurrence('Hidden', occurrence('Part', solid=True), visible=False)
        targets, stats = self.resolve([group, hidden, self.frame])
        self.assertEqual([t.occurrence for t in targets], [self.frame, mesh])
        self.assertEqual(stats['empty_occurrences'], 1)
        self.assertEqual(stats['hidden_branches'], 1)

    def test_split_and_whole_nested_with_hidden_and_overlapping_roots(self):
        bolt = occurrence('Bolt', solid=True)
        cover = occurrence('Cover', bolt, solid=True)
        hidden = occurrence('Hidden', occurrence('Nut', solid=True), visible=False)
        parent = occurrence('Housing', cover, hidden, solid=True)
        parent.bRepBodies.extend([Obj(isVisible=True, isSolid=True), Obj(isVisible=False, isSolid=True)])
        parent.meshBodies.extend([Obj(isVisible=True), Obj(isVisible=False)])
        bolt.assemblyContext = cover
        cover.assemblyContext = parent
        parent.assemblyContext = None
        selected = [bolt, parent, cover]
        split, stats = self.resolve(selected)
        self.assertEqual([(t.key, t.kind, t.body_count) for t in split],
                         [('Housing', 'own', 3), ('Cover', 'own', 1), ('Bolt', 'part', 1)])
        self.assertEqual(stats['hidden_branches'], 1)
        self.assertEqual([p.occurrence.fullPathName for p in split[0].parts], ['Housing'])
        self.assertFalse(split[0].parts[0].native_leaf)
        whole, _ = self.resolve(selected, True)
        self.assertEqual([(t.key, t.kind, t.body_count) for t in whole], [('Housing', 'whole', 5)])
        self.assertEqual([p.occurrence.fullPathName for p in whole[0].parts], ['Housing', 'Cover', 'Bolt'])

    def test_parent_stl_contains_only_own_bodies_and_fails_closed(self):
        bolt = occurrence('Bolt', solid=True)
        parent = occurrence('Housing', bolt, solid=True)
        parent.bRepBodies.append(Obj(isVisible=True, isSolid=True))
        own = self.resolve([parent])[0][0]
        manager = Mock()
        triangle = ([0, 0, 0, 1, 0, 0, 0, 1, 0], [0, 1, 2])
        get_mesh = Mock(side_effect=[triangle, triangle, triangle, ValueError('bad geometry')])
        self.env.update(_triangle_data=get_mesh, _unit_name=lambda u: 'Millimeter')
        with tempfile.TemporaryDirectory() as folder:
            args = (manager, own, folder, set(), 'Medium', None, 1, 'V1')
            out, count = self.env['export_one'](*args)
            self.assertEqual(count, 2)
            self.assertEqual([call.args[1] for call in get_mesh.call_args_list], parent.bRepBodies)
            self.assertEqual(struct.unpack_from('<f', Path(out).read_bytes(), 84+24)[0], 10.0)
            with self.assertRaisesRegex(ValueError, 'bad geometry'):
                self.env['export_one'](*args)
            self.assertEqual(list(Path(folder).iterdir()), [Path(out)])
            manager.execute.assert_not_called()

    def test_incomplete_assembly_cannot_fall_back_to_parent(self):
        unreadable = occurrence('Broken', solid=True)
        unreadable.childOccurrences = None
        parent = occurrence('Parent', unreadable, solid=True)
        self.assertEqual(self.resolve([parent], True)[0], [])
        split, stats = self.resolve([parent])
        self.assertEqual(len(split), 1)
        self.assertFalse(split[0].parts[0].native_leaf)
        self.assertEqual(stats['uninspectable_branches'], 1)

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
        fields = dict(refinement=Obj(selectedItem=Obj(name=tr('Medium'))))
        output = dict(export_button=button,
                      custom_filename=Obj(isEnabled=False, value=''),
                      filename_suffix=Obj(value=''), open_folder_after_export=Obj(value=False))
        selection = Obj(id='components', selectionCount=1, selection=lambda i: Obj(entity=selected))
        inputs = dict(components=selection, whole_assembly=Obj(id='whole_assembly', value=False), output=Obj(children=Obj(itemById=output.get)),
                      unit_type=Obj(selectedItem=Obj(name=tr('Millimeter'))),
                      refinement_settings=Obj(children=Obj(itemById=fields.get)))
        cmd = Obj(commandInputs=Obj(itemById=inputs.get), isValid=True)
        handler = self.env['_HTMLExport'](cmd)
        changed = self.env['_Changed'](cmd, handler)
        selected = self.frame
        changed.notify(Obj(input=selection))
        button.sendInfoToHTML.assert_called_with("reset_selection", handler.items.payload)

        def submit(action, **data):
            data.setdefault('revision', handler.items.revision)
            args = Obj(action=action, browserCommandInput=button, data=json.dumps(data))
            handler.notify(args)
            self.assertFalse(handler.busy)
            return args.returnData

        def check(excluded):
            return json.loads(submit('set_excluded', excluded=excluded))

        for i in range(4):
            result = submit('export_selected')
            if i == 2:
                self.assertEqual(result, 'ERROR')
            else:
                self.assertTrue(json.loads(result)['valid'])
            selected = self.logo
            changed.notify(Obj(input=selection))
            self.assertFalse(handler.items.valid)
            selected = self.frame
            changed.notify(Obj(input=selection))
            self.assertTrue(handler.items.valid)
            self.assertEqual(json.loads(handler.items.payload)['rows'][0][2], 'Frame.stl')
        a = occurrence('A:1', solid=True)
        b = occurrence('A:2', solid=True)
        a.component.name = b.component.name = 'A'
        selected = occurrence('parent', a, b)
        original = json.loads(submit('list_ready'))
        self.assertEqual([r[2] for r in original['rows']], ['A.stl', 'A_002.stl'])
        self.assertEqual([r[2] for r in check([0])['rows']], [None, 'A.stl'])
        self.assertTrue(output['custom_filename'].isEnabled)
        mode = inputs['whole_assembly']
        mode.value = True
        changed.notify(Obj(input=mode))
        self.assertEqual(submit('export_selected', revision=original['revision']), 'STALE')
        whole = json.loads(submit('list_ready'))
        self.assertTrue(whole['whole'])
        self.assertEqual(whole['rows'], [['parent', 'parent', 'parent.stl', 'whole', 2]])
        self.assertFalse(check([0])['valid'])
        mode.value = False
        changed.notify(Obj(input=mode))
        split = json.loads(submit('list_ready'))
        self.assertEqual([r[2] for r in split['rows']], [None, 'A.stl'])
        output['custom_filename'].value = 'My Part'
        output['filename_suffix'].value = 'V2'
        self.assertEqual(json.loads(submit('list_ready'))['rows'][1][2], 'My Part_V2.stl')
        self.assertFalse(check([0,1])['valid'])
        submit('export_selected')
        self.assertEqual(dialog.showDialog.call_count, 4)
        check([0])
        selected = occurrence('parent', b, a, self.frame)
        self.assertEqual(submit('export_selected'), 'STALE')
        self.assertEqual([t.occurrence for t in handler.items.targets], [b, self.frame])
        check([1,2])
        dialog.showDialog = Mock(return_value=1)
        export.side_effect = None
        export.return_value = ('A_V2.stl', 100)
        submit('export_selected')
        self.assertIs(export.call_args.args[1].occurrence, b)
        self.assertEqual(export.call_args.args[-1], 'A')
        self.assertEqual(export.call_count, 3)
        self.assertEqual(len(list(Path(temp.name).glob('BatchSTL_report_*.txt'))), 1)
        report = next(Path(temp.name).glob('BatchSTL_report_*.txt')).read_text(encoding='utf8')
        self.assertIn('导出失败' if chinese else 'FAILED', report)
        self.assertIn('Frame: invalid geometry', report)
