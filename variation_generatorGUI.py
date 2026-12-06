from PySide6 import QtWidgets, QtCore
from PySide6.QtCore import Qt
import maya.cmds as cmds
import maya.OpenMayaUI as omui
from shiboken6 import wrapInstance

from variation_generator import VariationGen

def get_main_maya_win():
    main_win = omui.MQtUtil.mainWindow()
    return wrapInstance(int(main_win), QtWidgets.QWidget)

class Var_GenGUI(QtWidgets.QDialog):
     
    def __init__(self):
        super().__init__(parent=get_main_maya_win())
        self.variationGenerator = VariationGen()
        self.setWindowTitle("Street Elevation Variations")
        self.positions = [None,None,None]
        self.create_layout()
        self.create_connections()

    def create_layout(self):
        self.main_lay = QtWidgets.QVBoxLayout()
        self.resize(300, 300)
        self.import_btn = QtWidgets.QPushButton("Import Model")
        self.import_btn.setFixedSize(100,20)
        self.main_lay.addWidget(self.import_btn)
        self._position_buttons()
        self.main_lay.addStretch()
        self.setLayout(self.main_lay)

    def _position_buttons(self):
        self.form_lay = QtWidgets.QFormLayout()
        self.position_btns = []
        for i in range(len(self.positions)):
            btn = QtWidgets.QPushButton(f"Position {i+1}")
            btn.setFixedSize(100,20)
            self.form_lay.addRow(btn)
        self.main_lay.addLayout(self.form_lay)

    def import_file(self):
        file_path, _ = QtWidgets.QFileDialog.getOpenFileName(self,"Select a File","", "OBJ Files (*.obj)")
    
        if file_path:
            new_nodes = cmds.file(file_path, i=True, type="OBJ", returnNewNodes=True)
            transforms = cmds.ls(new_nodes, type = "transform")
            if transforms:
                cmds.select(transforms[0], replace=True)

    def set_pivot(self, obj):
        position = cmds.exactWorldBoundingBox(obj)
        height_min = position[1]
        center_width = (position[0] + position[3])/2.0
        depth_max= position[5]
        cmds.xform(obj, pivots=(center_width, height_min, depth_max), worldSpace=True)

    def parent_positions(self,parent,child):
        parent_all = cmds.ls(parent, long=True)[0]
        current_parent = cmds.listRelatives(child, parent=True, fullPath=True) or []
        if parent_all not in current_parent:
            child = cmds.parent(child, parent_all)[0]
        return cmds.ls(child, long=True)[0]

    def unparent_positions(self):
        for i, obj in enumerate(self.positions):
            if obj and cmds.objExists(obj):
                if cmds.listRelatives(obj, parent=True):
                    obj = cmds.parent(obj, world=True)[0]
                self.positions[i] = cmds.ls(obj, long=True)[0]
            else:
                self.positions[i] = None

    def create_connections(self):
        self.import_btn.clicked.connect(self.import_file)
    
