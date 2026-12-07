from functools import partial
from pathlib import Path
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
        self.positions = [None,None,None,None,None,None]
        self.create_layout()
        self.create_connections()

    def create_layout(self):
        self.main_lay = QtWidgets.QHBoxLayout()
        self.resize(300, 300)
        self.import_btn = QtWidgets.QPushButton("Import Model")
        self.import_btn.setFixedSize(100,20)
        self.main_lay.addWidget(self.import_btn)
        self.main_lay.addStretch
        self.left_column = QtWidgets.QVBoxLayout()
        self._position_buttons()
        self.left_column.addStretch()
        self.right_column = QtWidgets.QVBoxLayout()
        self.lamppost_layout()
        self.right_column.addStretch()
        self.main_lay.addLayout(self.left_column)
        self.main_lay.addLayout(self.right_column)
        self.setLayout(self.main_lay)

    def lamppost_layout(self):
        self.form_lay = QtWidgets.QFormLayout()
        self.lamppost_btn = QtWidgets.QPushButton("Add Lampposts")
        self.form_lay.addRow(self.lamppost_btn)
        self.lamppost_slider = QtWidgets.QSlider(Qt.Orientation.Horizontal)
        self.lamppost_slider.setRange(-5,5)
        self.form_lay.addRow("Starting Point",self.lamppost_slider)
        self.Xslider_label = QtWidgets.QLabel("0", self)
        self.form_lay.addRow("Value:",self.Xslider_label)
        self.lamppost_count_spinbx =QtWidgets.QSpinBox()
        self.lamppost_count_spinbx.setMinimum(1)
        self.form_lay.addRow("# of Lampposts", self.lamppost_count_spinbx)
        self.lamppost_spacing_dspinbx = QtWidgets.QDoubleSpinBox()
        self.lamppost_spacing_dspinbx.setSingleStep(.25)
        self.lamppost_spacing_dspinbx.setMinimum(.25)
        self.form_lay.addRow("Lamppost Spacing", self.lamppost_spacing_dspinbx)
        self.main_lay.addLayout(self.form_lay)

    def _position_buttons(self):
        self.form_lay = QtWidgets.QFormLayout()
        self.position_btns = []
        self.spacing_dspinbxs = []

        for i in range(len(self.positions)):
            btn = QtWidgets.QPushButton(f"Position {i+1}")
            btn.setFixedSize(100,20)
            self.position_btns.append(btn)
            self.form_lay.addRow(btn)

            if i < len(self.positions) -1:
                spacing_dspinbx = QtWidgets.QDoubleSpinBox()
                spacing_dspinbx.setRange(0,15)
                spacing_dspinbx.setSingleStep(.25)
                spacing_dspinbx.setValue(0)
                self.spacing_dspinbxs.append(spacing_dspinbx)
                self.form_lay.addRow(f"Spacing {i + 1}-{i + 2}:", spacing_dspinbx)
        
        self.main_lay.addLayout(self.form_lay)

    def import_file(self):
        file_path, _ = QtWidgets.QFileDialog.getOpenFileName(self,"Select a File","", "OBJ Files (*.obj)")
    
        if file_path:
            obj_name = Path(file_path).stem
            new_nodes = cmds.file(file_path, i=True, type="OBJ", namespace=":", mergeNamespacesOnClash=True, returnNewNodes=True)
            transforms = cmds.ls(new_nodes, type = "transform")
            if transforms:
                name = cmds.rename(transforms[0], obj_name)
                cmds.select(name, replace=True)

    def set_pivot(self, obj):
        position = cmds.exactWorldBoundingBox(obj)
        height_min = position[1]
        center_width = (position[0] + position[3])/2.0
        depth_max= position[5]
        cmds.xform(obj, pivots=(center_width, height_min, depth_max), worldSpace=True)

    def get_width(self, obj):
            building_shape = cmds.listRelatives(obj, shapes=True, fullPath=True) or [obj]
            position = cmds.exactWorldBoundingBox(building_shape)
            width = position[3] - position[0]
            return width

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

    def arrangement(self):
        active_buildings = []
        for i, obj in enumerate(self.positions):
            if obj and cmds.objExists(obj):
                active_buildings.append(i)
            else:
                self.positions[i] = None
        if not active_buildings:
            return
        building1 = active_buildings[0]
        slot1 = self.positions[building1]
        if cmds.listRelatives(slot1, parent=True):
            slot1 = cmds.parent(slot1, world=True)[0]
        slot1 = cmds.ls(slot1, long=True)[0]
        self.positions[building1] = slot1
        cmds.move(0,0,0, slot1, rpr=True)
        building1_world = cmds.xform(slot1, query=True, rotatePivot=True, worldSpace=True)
        current_xvalue = building1_world[0]
        for i in range(1, len(active_buildings)):
            prev_building = active_buildings[i-1]
            current_buidling = active_buildings[i]
            prev_obj = self.positions[prev_building]
            current_obj = self.parent_positions(slot1, self.positions[current_buidling])
            self.positions[current_buidling] = current_obj
            prev_width = self.get_width(prev_obj)
            current_width = self.get_width(current_obj)
            space = self.spacing_dspinbxs[prev_building].value()
            current_xvalue += (prev_width/2.0) + space + (current_width/2.0)

            cmds.move(current_xvalue, building1_world[1], building1_world[2], current_obj, rpr=True)

    def set_positions(self, slot_index):
        targets = cmds.ls(selection=True, type="transform", long=True)
        if not targets:
            return

        selected_building = targets[0]
        self.unparent_positions()
        if not cmds.objExists(selected_building):
            selected_building = selected_building.split("|")[-1]
        if cmds.listRelatives(selected_building, parent=True):
            selected_building = cmds.parent(selected_building, world=True)[0]
        selected_building = cmds.ls(selected_building, long=True)[0]
        for i, existing in enumerate(self.positions):
            if existing == selected_building and i !=slot_index:
                self.positions[i] = None
        self.set_pivot(selected_building)
        self.positions[slot_index] = selected_building
        self.arrangement()

    def create_connections(self):
        self.import_btn.clicked.connect(self.import_file)
        self.lamppost_btn.clicked.connect(self.create)
        self.lamppost_slider.valueChanged.connect(self.live_lamppost_update)
        self.lamppost_count_spinbx.valueChanged.connect(self.live_lamppost_update)
        self.lamppost_spacing_dspinbx.valueChanged.connect(self.live_lamppost_update)
        for i, btn in enumerate(self.position_btns):
            btn.clicked.connect(partial(self.set_positions, i))

        for spinbox in self.spacing_dspinbxs:
            spinbox.valueChanged.connect(self.arrangement)

    @QtCore.Slot()
    def live_lamppost_update(self):
        xvalue = self.lamppost_slider.value()
        amount_value = self.lamppost_count_spinbx.value() 
        spacing_value = self.lamppost_spacing_dspinbx.value()       
        self.Xslider_label.setText(f"{xvalue}")
        self.variationGenerator.lamppost_translateX = xvalue      
        grp = getattr(self.variationGenerator, "lamppost_grp", None)        
        if grp and cmds.objExists(grp):
            amt_changed = self.variationGenerator.lamppost_amt != amount_value
            spacing_changed = self.variationGenerator.lamppost_spacing != spacing_value

            if amt_changed or spacing_changed:
                self.variationGenerator.lamppost_amt = amount_value
                self.variationGenerator.lamppost_spacing = spacing_value
                self.variationGenerator.create_lampposts()
                grp = self.variationGenerator.lamppost_grp

            cmds.setAttr(f"{grp}.translateX", xvalue)

    @QtCore.Slot()
    def create(self):
        self.variationGenerator.lamppost_amt = self.lamppost_count_spinbx.value()
        self.variationGenerator.create_lampposts()
        self.live_lamppost_update()