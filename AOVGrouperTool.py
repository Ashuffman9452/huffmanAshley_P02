import importlib

# TODO: Nest into a folder to extract to maya scripts and allow the reload to work properly.
# TODO: Additionally, change the name of the file to something more appealing than FinalProject.py.
import FinalProject
importlib.reload(FinalProject)

import maya.app.renderSetup.model.renderSetup as renderSetup
import maya.cmds as cmds
import maya.OpenMayaUI as omui

from PySide6 import QtCore, QtWidgets
from shiboken6 import wrapInstance


def get_maya_main_window():
    """Returns Maya's main window as a Qt QWidget so our UI stays on top."""
    main_win_ptr = omui.MQtUtil.mainWindow()
    return wrapInstance(int(main_win_ptr), QtWidgets.QWidget)


def is_group(node):
    """Returns True if the transform node has no shape nodes directly under it."""
    if cmds.nodeType(node) != "transform":
        return False
    
    camera_name = node.split("|")[-1]
    if camera_name in ["persp", "top", "front", "side"]:
        return False

    shapes = cmds.listRelatives(node, shapes=True, fullPath=True)
    return not bool(shapes)


class RenderLayerGroupTool(QtWidgets.QDialog):

    def __init__(self, parent=get_maya_main_window()):
        super().__init__(parent)
        self.setWindowTitle("Render Layer Group Builder")
        self.resize(320, 450)

        self.build_ui()
        self.populate_tree()

    def build_ui(self):
        layout = QtWidgets.QVBoxLayout(self)

        # Hierarchy Tree Widget
        self.tree = QtWidgets.QTreeWidget()
        self.tree.setHeaderLabel("Scene Group Hierarchy")
        self.tree.setSelectionMode(
            QtWidgets.QAbstractItemView.ExtendedSelection
        )
        layout.addWidget(self.tree)

        #TODO: Refresh Button to prevent needing to rerun code if a group is added or removed from the scene.
        self.refresh_btn = QtWidgets.QPushButton("Refresh Hierarchy")
        layout.addWidget(self.refresh_btn)

        # Layer Name Input
        form_layout = QtWidgets.QHBoxLayout()
        form_layout.addWidget(QtWidgets.QLabel("Layer Name:"))
        self.layer_name_input = QtWidgets.QLineEdit("New_Render_Layer")
        form_layout.addWidget(self.layer_name_input)
        layout.addLayout(form_layout)

        # Create Layer Button
        self.create_btn = QtWidgets.QPushButton(
            "Add Selected Groups to Render Layer"
        )
        self.create_btn.clicked.connect(self.add_to_render_layer)
        layout.addWidget(self.create_btn)

    def populate_tree(self):
        """Clears the tree and recursively scans top-level transforms."""
        self.tree.clear()
        top_nodes = cmds.ls(assemblies=True, long=True) or []

        for node in top_nodes:
            if is_group(node):
                self._add_group_recursive(node, parent_item=None)

        self.tree.expandAll()

    def _add_group_recursive(self, full_path, parent_item):
        """Creates a QTreeWidgetItem for a group and walks its children."""
        short_name = full_path.split("|")[-1]
        item = QtWidgets.QTreeWidgetItem([short_name])

        # Store the unique full DAG path in UserRole metadata
        item.setData(0, QtCore.Qt.UserRole, full_path)

        if parent_item is None:
            self.tree.addTopLevelItem(item)
        else:
            parent_item.addChild(item)

        # Find child transforms and continue walking down the hierarchy
        children = (
            cmds.listRelatives(full_path, children=True, type="transform", fullPath=True)
            or []
        )
        for child in children:
            if is_group(child):
                self._add_group_recursive(child, parent_item=item)

    def add_to_render_layer(self):
        """Creates a Render Setup layer/collection and populates it with selected groups."""
        selected_items = self.tree.selectedItems()
        if not selected_items:
            cmds.warning("Select at least one group from the tree first.")
            return

        layer_name = self.layer_name_input.text().strip()
        if not layer_name:
            cmds.warning("Please enter a valid render layer name.")
            return

        # Extract the stored full DAG paths from selected UI items
        group_paths = [
            item.data(0, QtCore.Qt.UserRole) for item in selected_items
        ]

        # Access Maya's Render Setup API
        rs = renderSetup.instance()
        render_layer = rs.createRenderLayer(layer_name)
        collection = render_layer.createCollection(f"{layer_name}_col")

        # Add the selected groups to the collection's static selection
        selector = collection.getSelector()
        selector.staticSelection.set(group_paths)

        # Switch to the newly created layer so you can see the result immediately
        rs.switchToLayer(render_layer)
        print(f"Added {len(group_paths)} group(s) to '{layer_name}'.")


## TODO: Close existing instance if re-running the script
try:
    group_tool_ui.close()
    group_tool_ui.deleteLater()
except (NameError):
    pass

## TODO: Create a command to easily run in the maya script editor to run the tool without needing to copy/paste the module each time.

group_tool_ui = RenderLayerGroupTool()
group_tool_ui.show()