import maya.cmds as cmds
import random

class VariationGen():

    def __init__(self):
        self.lamppost_height = 1
        self.lamppost_amt = 3
        self.lamppost_spacing = .5
        self.lamppost_translateX = 0

    def create_lampposts(self):
            if hasattr(self, "lamppost_grp") and cmds.objExists(self.lamppost_grp):
                cmds.delete(self.lamppost_grp)
            self.lamppost_grp = cmds.group(empty=True, name="Lampposts_GRP")
            self.lamppost_objs = []

            for i in range(self.lamppost_amt):    
                self.lamppost_obj, self.lamppost_node = cmds.polyCylinder(name=f"Lamppost{i+1}", height=self.lamppost_height, radius=.10)
                cmds.setAttr(f"{self.lamppost_obj}.translateY", self.lamppost_height/2)
                cmds.setAttr(f"{self.lamppost_obj}.translateZ", .5)
                cmds.setAttr(f"{self.lamppost_obj}.translateX", i*self.lamppost_spacing)
                cmds.parent(self.lamppost_obj, self.lamppost_grp)
                self.lamppost_objs.append(self.lamppost_obj)