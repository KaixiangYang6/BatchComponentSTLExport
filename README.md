# Batch Component STL Export

[简体中文使用说明](README.zh-CN.md)

The add-in reads Fusion’s interface language at startup. Both Chinese language settings use Simplified Chinese. All other languages use English. Restart Fusion after changing its language.

**A batch STL export add-in for Autodesk Fusion**

**Version:** 1.3.1<br>
**Original Author:** Kai  
**Original Development Date:** December 14, 2026  
**Latest Update:** December 27, 2026

---

## Overview

Select a parent assembly in Fusion and use the export checklist to choose which parts to print. You can leave screws and nuts out of the batch without changing the selection, visibility or structure of your design. Each checked occurrence produces a separate binary STL file.

[Download the bundle](https://github.com/KaixiangYang6/BatchComponentSTLExport/releases/download/v1.3.1/BatchComponentSTLExport_v1.3.1_bundle.zip) · [Download the manual install package](https://github.com/KaixiangYang6/BatchComponentSTLExport/releases/download/v1.3.1/BatchComponentSTLExport_v1.3.1_ManualInstall.zip) · [Installation and upgrades](#installation)

## Open the export checklist

In the **Design** workspace, all three shortcuts open the same **Batch Component STL Export** panel.

| Where | How to open it |
| --- | --- |
| **SOLID → Export** | Click the add-in icon in the **Export** panel, just before **Select**. |
| **Component context menu** | Right-click a component in the Browser and choose **Batch Component STL Export**. If **Save As Mesh** is present, the add-in appears directly below it. |
| **Utilities → Add-ins** | Use the original toolbar button. |

To start with several components, select them together and right-click one of the selected nodes. The checklist opens with your selection. If the menu item is missing, finish any active command and right-click a component node. A face or body alone does not show this shortcut.

## Example — Export three parts from a nine-part assembly

1. Right-click the parent assembly in the Browser and choose **Batch Component STL Export**. If it has nine eligible children, the checklist shows **Selected 9 / 9**.
2. Click **Exclude by name…**. The default keywords are `screw nut bolt 螺钉 螺丝 螺母`. Review the highlighted rows before you apply the change. A name such as `Bracket M3` stays checked because the defaults do not include `M3`.
3. If the six fasteners match, click **Exclude 6**. The counter changes to **Selected 3 / 9**. You can recheck individual rows or click **Undo**.
4. Check the three filenames, click **Export Selected**, and choose a destination folder.

The checklist follows the [visibility rules](#2-visibility-based-export). A parent with visible bodies of its own appears as one export target. To export individual children in that case, select those children directly in Fusion.

## Key Features

### 1. Batch Component Selection

- Select multiple component occurrences directly in the Fusion graphics viewport.
- Select multiple component occurrences from the Browser.
- Export each eligible component occurrence as an independent STL file.
- Preserve the original assembly and component structure.

### 2. Visibility-Based Export

- Automatically filter out hidden component occurrences.
- Recursively evaluate nested component visibility.
- If a component has its own visible solid or mesh bodies, export that occurrence as one STL. Its children are not exported separately unless you select them explicitly.
- If it has no visible bodies of its own, check its visible children recursively. Skip empty components and components that contain only sketches.
- If a parent component is hidden, its entire component branch is excluded, even if individual child visibility settings are enabled.
- Prevent unintended exports of hidden geometry.

### 3. Export Checklist

| Action | How it works |
| --- | --- |
| Include or exclude an item | Click the checkbox or the row. An unchecked row stays visible and is marked **Excluded**. |
| Select or clear all | Use the checkbox beside **Selected**. A dash means only some rows are checked. |
| Change a range | Click the first row of the range, then hold **Shift** and click the last row. The last click sets the whole range, including both ends. |
| Exclude matching names | Click **Exclude by name…** and separate keywords with spaces or commas. The add-in looks for any keyword anywhere in the component name, ignoring case. It checks only currently included rows and ignores the filename suffix. |
| Review or reverse a change | Check the highlights and count, then confirm or click **Cancel**. **Undo** reverses checklist changes while the list of occurrences stays the same. |

The checklist tracks each occurrence by its assembly path. Instances with the same component name can be checked independently. Changing the filename suffix keeps your choices. Closing the command clears the checklist.

### 4. Filenames and Preview

- With exactly one item checked, edit **File Name** even if you selected a parent with many children.
- **Filename Suffix** applies to all checked items. The default `V1` produces `Bracket_V1.stl`. Clear it for `Bracket.stl`.
- The preview updates as you change the checklist or naming fields. Hover over a long row to see the full name and assembly path.
- Duplicate filenames receive a number such as `_002`. The final number may change when you choose a folder that already contains matching files.

### 5. STL Export Settings

- STL (Binary) export format.
- Selectable output units.
- Low, Medium, High, and Custom mesh refinement settings.
- Medium is the default refinement level.
- Adjustable mesh refinement parameters.
- Native Fusion refinement presets with read-only parameter values.
- Custom refinement values can be configured when needed.

### 6. Output Management

- Choose a custom destination folder.
- Existing files are never overwritten.
- Automatically handle filename conflicts.
- Optionally open the destination folder after export.
- Canceling the folder selection returns to the add-in interface without losing the current settings.

### 7. Command Panel

- The panel resizes to fit its contents as you expand or collapse sections.
- **Refinement Settings** starts collapsed. Expand it to inspect or change the mesh settings.
- The preview adjusts its row count to the available space to keep **Export Selected** in view at the bottom of the panel.

## Workflow

1. Open the [export checklist](#open-the-export-checklist) from **SOLID → Export**, **Utilities → Add-ins**, or the component context menu. Select any additional visible components in the viewport or Browser.
2. Set **Unit Type** to match your slicer. Expand **Refinement Settings** if you want to change the default **Medium** mesh quality.
3. In **Output**, check the parts you want to export, adjust the filename or suffix, and review the filenames. Up to nine rows are visible at once. Scroll within the list to see more.
4. Click **Export Selected** and choose a folder. If the button is disabled, check at least one item, finish or cancel any open name filter, and verify any custom refinement values.
5. Review the counts for exported, failed and excluded items. If a part fails, check the `BatchSTL_report_*.txt` file in the destination folder, correct the problem and retry.

## Installation

Choose **one** installation method. Both packages include the same English and Simplified Chinese interface. To upgrade, close Fusion and replace the existing add-in folder with the new folder of the same name. Keep only one installation active.

### Option 1 — Load from your device (Windows and macOS)

1. Download [BatchComponentSTLExport_v1.3.1_ManualInstall.zip](https://github.com/KaixiangYang6/BatchComponentSTLExport/releases/download/v1.3.1/BatchComponentSTLExport_v1.3.1_ManualInstall.zip) and extract the entire ZIP to a permanent location. Keep the Python file, manifest, and `resources` folder together.
2. In Autodesk Fusion (Fusion 360), press `Shift + S` to open **Scripts and Add-Ins**.
3. Click the arrow next to **+** at the top of the dialog and choose **Script or add-in from device**.
4. Open the extracted `BatchComponentSTLExport` folder, select **`BatchComponentSTLExport.py`**, and click **Open**.
5. Find **Batch Component STL Export** in the list and turn on its **Run** switch if it is off. To narrow the list, select **Add-ins** under **Type** and **From device** under **Source**.
6. Optionally, check **Run on Startup** to load the add-in whenever Fusion starts.

Keep the extracted folder in place. This completes the manual installation. You can skip the bundle instructions below.

### Option 2 — Install the bundle

Download [BatchComponentSTLExport_v1.3.1_bundle.zip](https://github.com/KaixiangYang6/BatchComponentSTLExport/releases/download/v1.3.1/BatchComponentSTLExport_v1.3.1_bundle.zip). Extract the ZIP. It already contains the `BatchComponentSTLExport.bundle` folder with `PackageContents.xml` and `Contents` directly inside it. Copy this folder as is, without creating another `.bundle` folder.

#### Windows

1. Copy the entire `BatchComponentSTLExport.bundle` folder.
2. In File Explorer, enter the following path in the address bar:

```text
%APPDATA%\Autodesk\ApplicationPlugins
```

3. Paste `BatchComponentSTLExport.bundle` into the `ApplicationPlugins` folder.
4. Restart Autodesk Fusion.

#### macOS — Autodesk Website / Web Install

1. Open Finder.
2. Press **Command + Shift + G** to open **Go to Folder**.
3. Enter the following path:

```text
~/Library/Application Support/Autodesk/ApplicationPlugins
```

4. Copy the entire `BatchComponentSTLExport.bundle` folder into `ApplicationPlugins`.
5. Restart Autodesk Fusion.

If the `ApplicationPlugins` folder does not exist, create it at the path above.

#### macOS — Mac App Store (MAS) Build

For a Fusion installation running in the Mac App Store sandbox, use the sandbox-specific location instead:

```text
~/Library/Containers/com.autodesk.mas.fusion360/Data/Library/Application Support/Autodesk/ApplicationPlugins
```

Use Finder's **Go to Folder** command (**Command + Shift + G**) to open this location. If the `ApplicationPlugins` folder does not exist, create it, then copy the entire `BatchComponentSTLExport.bundle` folder into it.

**Important:** Use the path that matches the way Autodesk Fusion is installed on your Mac. The regular web installation and the Mac App Store sandbox use different locations.

#### Launch the Add-In

1. Restart Autodesk Fusion after copying the bundle.
2. Open **Scripts and Add-Ins** using `Shift + S`, or open it from **Utilities → Add-ins** in the **Design** workspace.
3. Under **Type**, select **Add-ins**.
4. Locate **Batch Component STL Export** and click **Run** if it has not started automatically.
5. Enable **Run on Startup** if you want the add-in to load automatically when Fusion starts.

The `.bundle` package includes `PackageContents.xml`, the add-in manifests, the Python program, icons, and supporting resources.

#### macOS Installation Notes

- The macOS `Library` folder is normally hidden in Finder. **Command + Shift + G** lets you enter the full path directly.
- Copy the `.bundle` folder itself. Do not rename it or move only its internal `Contents` folder.
- To inspect the bundle contents in Finder, right-click the `.bundle` folder and choose **Show Package Contents**. This is for inspection only; keep the original bundle structure intact.
- If macOS reports a permissions problem while copying, select the `ApplicationPlugins` folder in Finder, choose **File > Get Info**, and check that your user account has **Read & Write** access.

## Uninstallation

### Temporarily Disable the Add-In

1. Open the Scripts and Add-Ins dialog.
2. Select **Batch Component STL Export**.
3. Click **Stop**.
4. Disable **Run on Startup** if enabled.

### Permanently Uninstall on Windows

1. Close Autodesk Fusion.
2. Open:

```text
%APPDATA%\Autodesk\ApplicationPlugins
```

3. Delete the entire `BatchComponentSTLExport.bundle` folder.

### Permanently Uninstall on macOS

1. Stop the add-in and disable **Run on Startup**.
2. Quit Autodesk Fusion.
3. In Finder, press **Command + Shift + G**.
4. Open the same `ApplicationPlugins` location used during installation:
   - **Autodesk website / web install:**

```text
~/Library/Application Support/Autodesk/ApplicationPlugins
```

   - **Mac App Store (MAS) build:**

```text
~/Library/Containers/com.autodesk.mas.fusion360/Data/Library/Application Support/Autodesk/ApplicationPlugins
```

5. Delete the entire `BatchComponentSTLExport.bundle` folder.
6. Restart Autodesk Fusion.

Uninstalling the add-in does not affect existing Fusion design files or previously exported STL files.

## Compatibility

- **Application:** Autodesk Fusion
- **Extension Type:** Python Add-In (`.bundle`)
- **Export Format:** STL (Binary)
- **Supported Operating Systems:** Windows and macOS (Autodesk website/web installation and Mac App Store sandbox paths)
- **Intended Use:** Component-based 3D printing workflows

Compatibility should be verified against the Autodesk Fusion version used in your environment.

## macOS Troubleshooting

If the add-in does not appear in the Scripts and Add-Ins dialog:

- Confirm that the bundle was copied to the correct `ApplicationPlugins` directory for your Fusion installation type.
- Confirm that the folder is named exactly `BatchComponentSTLExport.bundle`.
- Confirm that `PackageContents.xml` is directly inside the `.bundle` folder.
- Check that your macOS user account has permission to read the bundle and write to the `ApplicationPlugins` folder.
- Quit and restart Fusion after correcting the installation.

For reference, Autodesk documents the bundle locations and package structure in its Fusion publishing and installation guidance:
- [Autodesk Fusion publishing guidelines](https://aps.autodesk.com/marketplace/publisher-center/fusion-publisher-guidelines)
- [Autodesk Fusion add-in installation locations](https://autodeskfusion360.github.io/Installation.html)

## Developer Information

**Original Author:** Kai

**Original Development Date:** December 14, 2026

**Social Media:**

- Xiaohongshu: Kai
- Douyin: Kai
- Bilibili: 装置设计Kai
- Instagram: @kaixiang_yang_

## Technical Support

For installation assistance, bug reports, feature requests, or other product-related questions, please contact the developer directly via Instagram.

**Instagram:** @kaixiang_yang_

When reporting an issue, please include:

- Autodesk Fusion version.
- Add-in version.
- A description of the issue.
- Relevant screenshots or error messages.

The developer will respond as soon as possible.

## Version History

### v1.3.1 — December 27, 2026

- Open the existing export checklist directly from the new **Export** panel on the **SOLID** tab.
- Right-click one or more selected components to open the checklist with those components already selected.
- Keep the **Utilities → Add-ins** shortcut. Stopping the add-in removes its shortcuts and the empty Export panel.

### v1.3.0 — December 26, 2026

- Choose individual occurrences in the export preview, select or clear all, or Shift-click a range.
- Preview keyword matches before excluding parts by name. Undo changes without reselecting the assembly.
- See the checked count and updated filenames. Rename a single checked part and review the excluded count in the export results.
- Keep the export button below the scrollable list as the mesh settings expand or collapse.

### v1.2.4 — December 25, 2026

- Follow the Fusion interface language when the add-in starts. Chinese locales use Simplified Chinese. Other locales use English.
- Localize the export panel, button, folder prompt, results and failure reports. Keep component names, output filenames and STL settings unchanged.
- Include a Simplified Chinese guide in both packages.

### v1.2.3 — December 22, 2026

- The panel now fits its contents when you open it or expand and collapse a section. This removes the large gap below **Export Selected**.
- **Refinement Settings** starts collapsed with **Medium** selected. Expand it to change the mesh settings.
- The filename preview shows up to nine rows and shortens when space is limited. Scroll inside the preview to see all filenames.

### v1.2.2 — December 21, 2026

- Export a component with visible solid or mesh bodies even when it contains sketch-only children. Assemblies without visible bodies of their own still expand into eligible children.
- Skip empty and sketch-only components in the filename preview and STL export.
- Refresh **Export Selected** after a failed or cancelled export and when the selection changes.

### v1.2.1 — December 15, 2026

First updated release following the initial v1.2.0 release.

**User Interface Improvements**

- Removed the redundant Structure display row to simplify the command interface.
- Reduced the Native Fusion preset status display from two lines to one line.
- Increased the filename preview area from eight to nine visible rows.
- Optimized the vertical spacing of the Refinement Settings and Output sections.
- Improved the initial command panel height calculation using the active graphics viewport.
- The panel now requests an initial height based on the viewport height, leaving a 40-pixel margin to make better use of available screen space.
- Preserved the original Export Selected button and its existing HTML control structure.

**Bundle Packaging**

- Converted the original add-in folder structure into an Autodesk Fusion `.bundle` package.
- Added `PackageContents.xml` for Fusion bundle registration.
- Organized the Python program, manifest, icons, HTML resources, and documentation into the standard `Contents` directory.
- Preserved the original add-in ID and core export functionality.

**Core Functionality**

- Batch component selection and visibility filtering remain unchanged.
- Filename customization and conflict protection remain unchanged.
- STL export settings and mesh refinement functionality remain unchanged.
- Existing export behavior is preserved.

### v1.2.0 — December 14, 2026

Initial public release.

- Batch export of selected visible component occurrences.
- Viewport and Browser multi-selection.
- Recursive component visibility filtering.
- Custom filename and batch suffix support.
- Real-time filename preview.
- Adjustable STL export settings.
- Automatic filename conflict protection.
- Optional automatic opening of the output folder.
- Updated add-in interface and custom toolbar icon.

---

**Batch Component STL Export**

*Designed to make batch STL export in Autodesk Fusion faster, simpler, and more efficient.*
