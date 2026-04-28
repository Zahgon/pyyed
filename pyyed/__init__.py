import sys
import xml.etree.ElementTree as ET
from xml.dom import minidom

# Shared parameters
line_types = ["line", "dashed", "dotted", "dashed_dotted"]
font_styles = ["plain", "bold", "italic", "bolditalic"]
horizontal_alignments = ['left', 'center', 'right']
vertical_alignments = ['top', 'center', 'bottom']
custom_property_scopes = ["node", "edge"]
custom_property_types = ["string", "int", "double", "boolean"]

def checkValue(parameter_name, value, validValues = None):
    pass

class Label:
    graphML_tagName = None

    def __init__(self, text, height="18.1328125", width= None, 
                    alignment="center",
                    font_family="Dialog", 
                    font_size="12", 
                    font_style="plain",
                    horizontalTextPosition="center",
                    underlined_text = "false",
                    text_color="#000000", 
                    icon_text_gap="4", 
                    horizontal_text_position="center", 
                    vertical_text_position="center", 
                    visible="true",  
                    border_color = None,
                    background_color = None, 
                    has_background_color="false"):  

        #make class abstract
        if type(self) is Label:
            raise Exception('Label is an abstract class and cannot be instantiated directly')

        self._text = text 

        # Initialize dictionary for parameters
        self._params = {}        
        self.updateParam("horizontalTextPosition", horizontal_text_position, horizontal_alignments)
        self.updateParam("verticalTextPosition", vertical_text_position, vertical_alignments)
        self.updateParam("alignment", alignment, horizontal_alignments)
        self.updateParam("fontStyle", font_style, font_styles)


        #TODO: Implement range checks
        self.updateParam("fontFamily", font_family)
        self.updateParam("iconTextGap", icon_text_gap)
        self.updateParam("fontSize", font_size)
        self.updateParam("textColor", text_color)
        self.updateParam("visible", visible.lower(), ["true", "false"])
        self.updateParam("underlinedText" ,underlined_text.lower(), ["true", "false"])
        if background_color:
            has_background_color = "true"
        self.updateParam("hasBackgroundColor", has_background_color.lower(), ["true", "false"])
        self.updateParam("width", width)
        self.updateParam("height", height)
        self.updateParam("borderColor", border_color)
        self.updateParam("backgroundColor", background_color)


    def updateParam(self, parameter_name, value, validValues = None):
        pass
    
    def addSubElement(self, shape):
        pass

class NodeLabel(Label):
    validModelParams = {
        "internal" : ["t", "b", "c", "l", "r", "tl", "tr", "bl", "br"],
        "corners" : ["nw", "ne", "sw" , "se"],
        "sandwich" : ["n", "s"],
        "sides" : ["n", "e", "s", "w"],
        "eight_pos" : ["n", "e", "s", "w", "nw", "ne", "sw" , "se"]
    }

    graphML_tagName = "y:NodeLabel"

    def __init__(self, text, alignment="center", font_family="Dialog", font_size="12", font_style="plain", height="18.1328125", 
                    horizontalTextPosition="center", underlined_text = "false", icon_text_gap = "4",
                    text_color="#000000", horizontal_text_position="center", vertical_text_position="center", visible="true",  
                    has_background_color="false", width="55.708984375", model_name ="internal", 
                    border_color = None, background_color = None, model_position ="c"):  

        super().__init__(text, height, width, alignment, font_family, font_size, font_style, horizontalTextPosition,
                    underlined_text, text_color, icon_text_gap, horizontal_text_position, vertical_text_position, 
                    visible, border_color, background_color, has_background_color)

        self.updateParam("modelName", model_name, NodeLabel.validModelParams.keys())
        self.updateParam("modelPosition", model_position, NodeLabel.validModelParams[model_name])

class EdgeLabel(Label):

    validModelParams = {
        "two_pos" : ["head","tail"],
        "centered" : ["center"],
        "six_pos" : ["shead", "thead","head","stail", "ttail","tail"],
        "three_center"  : ["center", "scentr", "tcentr"],
        "center_slider" : None,
        "side_slider" : None
    }

    graphML_tagName = "y:EdgeLabel"

    def __init__(self, text, alignment="center", font_family="Dialog", font_size="12", font_style="plain", height="18.1328125", 
                    horizontalTextPosition="center", underlined_text = "false", icon_text_gap = "4",
                    text_color="#000000", horizontal_text_position="center", vertical_text_position="center", visible="true",  
                    has_background_color="false", width="55.708984375", model_name = "centered", model_position = "center",
                    border_color = None, background_color = None, 
                    preferred_placement=None):  
        
        super().__init__(text, height, width, alignment, font_family, font_size, font_style, horizontalTextPosition,
                    underlined_text, text_color, icon_text_gap, horizontal_text_position, vertical_text_position, 
                    visible, border_color, background_color, has_background_color)

        self.updateParam("modelName", model_name, EdgeLabel.validModelParams.keys())
        self.updateParam("modelPosition", model_position, EdgeLabel.validModelParams[model_name])
        self.updateParam("preferredPlacement", preferred_placement)

class CustomPropertyDefinition:

    def __init__(self, scope, name, property_type, default_value):
        """
        scope: [node|edge]
        name: name of the custom property
        property_type: [string|boolean|int|double]
                        boolean: Java keywords [true|false]
        default_value: any above datatype represented as a string
        """
        self.scope = scope
        self.name = name
        self.property_type = property_type
        self.default_value = default_value
        self.id = "%s_%s" % (self.scope, self.name)

    def convert(self):

        pass


class Group:
    validShapes = ["rectangle", "rectangle3d", "roundrectangle", "diamond", "ellipse",
               "fatarrow", "fatarrow2", "hexagon", "octagon", "parallelogram",
               "parallelogram2", "star5", "star6", "star6", "star8", "trapezoid",
               "trapezoid2", "triangle", "trapezoid2", "triangle"]

    def __init__(self, group_id, parent_graph, label=None, label_alignment="center", shape="rectangle",
                 closed="false", font_family="Dialog", underlined_text="false",
                 font_style="plain", font_size="12", fill="#FFCC00", transparent="false",
                 border_color="#000000", border_type="line", border_width="1.0", height=False,
                 width=False, x=False, y=False, custom_properties=None, description="", url=""):

        self.label = label
        if label is None:
            self.label = group_id

        self.parent = None
        self.group_id = group_id
        self.nodes = {}
        self.groups = {}
        self.parent_graph = parent_graph
        self.edges = {}
        self.num_edges = 0

        # node shape
        checkValue("shape", shape, Group.validShapes)
        self.shape = shape

        self.closed = closed

        # label formatting options
        self.font_family = font_family
        self.underlined_text = underlined_text
        
        checkValue("font_style", font_style, font_styles)
        self.font_style = font_style
        self.font_size = font_size

        checkValue("label_alignment", label_alignment, horizontal_alignments)
        self.label_alignment = label_alignment

        self.fill = fill
        self.transparent = transparent

        self.geom = {}
        if height:
            self.geom["height"] = height
        if width:
            self.geom["width"] = width
        if x:
            self.geom["x"] = x
        if y:
            self.geom["y"] = y

        self.border_color = border_color
        self.border_width = border_width

        checkValue("border_type",border_type,line_types)
        self.border_type = border_type

        self.description = description
        self.url = url

        # Handle Node Custom Properties
        for name, definition in Node.custom_properties_defs.items():
            if custom_properties:
                for k, v in custom_properties.items():
                    if k not in Node.custom_properties_defs:
                        raise RuntimeWarning("key %s not recognised" % k)
                    if name == k:
                        setattr(self, name, custom_properties[k])
                        break
                else:
                    setattr(self, name, definition.default_value)
            else:
                setattr(self, name, definition.default_value)

    def add_node(self, node_name, **kwargs):
        pass

    def add_group(self, group_id, **kwargs):
        pass

    def is_ancestor(self, node):
        pass

    def add_edge(self,  node1_name, node2_name, **kwargs):
        # pass node names, not actual node objects

        pass

    def convert(self):
        pass
        # ProxyAutoBoundsNode crap just draws bar at top of group


class Node:

    custom_properties_defs = {}

    validShapes = ["rectangle", "rectangle3d", "roundrectangle", "diamond", "ellipse",
               "fatarrow", "fatarrow2", "hexagon", "octagon", "parallelogram",
               "parallelogram2", "star5", "star6", "star6", "star8", "trapezoid",
               "trapezoid2", "triangle", "trapezoid2", "triangle"]

    def __init__(self, node_name, label=None, label_alignment="center", shape="rectangle", font_family="Dialog",
                 underlined_text="false", font_style="plain", font_size="12",
                 shape_fill="#FF0000", transparent="false", border_color="#000000",
                 border_type="line", border_width="1.0", height=False, width=False, x=False,
                 y=False, node_type="ShapeNode", UML=False,
                 custom_properties=None, description="", url=""):

        self.list_of_labels = [] # initialize list of labels
        if label:
            self.add_label(label, alignment=label_alignment,
                            font_family =  font_family, underlined_text = underlined_text,
                            font_style =  font_style, font_size =  font_size)    
        else:
            self.add_label(node_name, alignment=label_alignment,
                            font_family =  font_family, underlined_text = underlined_text,
                            font_style =  font_style, font_size =  font_size)  

        self.node_name = node_name    

        self.node_type = node_type
        self.UML = UML

        self.parent = None

        # node shape
        checkValue("shape", shape, Node.validShapes)
        self.shape = shape
  
        # shape fill
        self.shape_fill = shape_fill
        self.transparent = transparent

        # border options
        self.border_color = border_color
        self.border_width = border_width

        checkValue("border_type", border_type, line_types)
        self.border_type = border_type

        # geometry
        self.geom = {}
        if height:
            self.geom["height"] = height
        if width:
            self.geom["width"] = width
        if x:
            self.geom["x"] = x
        if y:
            self.geom["y"] = y

        self.description = description
        self.url = url

        # Handle Node Custom Properties
        for name, definition in Node.custom_properties_defs.items():
            if custom_properties:
                for k, v in custom_properties.items():
                    if k not in Node.custom_properties_defs:
                        raise RuntimeWarning("key %s not recognised" % k)
                    if name == k:
                        setattr(self, name, custom_properties[k])
                        break
                else:
                    setattr(self, name, definition.default_value)
            else:
                setattr(self, name, definition.default_value)

    def add_label(self, label_text, **kwargs):
        pass


    def convert(self):

        pass

    @classmethod
    def set_custom_properties_defs(cls, custom_property):
        pass


class Edge:
    custom_properties_defs = {}

    arrow_types = ["none", "standard", "white_delta", "diamond", "white_diamond", "short",
               "plain", "concave", "convex", "circle", "transparent_circle", "dash",
               "skewed_dash", "t_shape", "crows_foot_one_mandatory",
               "crows_foot_many_mandatory", "crows_foot_many_optional", "crows_foot_one",
               "crows_foot_many", "crows_foot_optional"]

    def __init__(self, node1, node2, label=None, arrowhead="standard", arrowfoot="none",
                color="#000000", line_type="line", width="1.0", edge_id="",
                label_background_color="", label_border_color="",
                source_label=None, target_label=None,
                custom_properties=None, description="", url=""):
        self.node1 = node1
        self.node2 = node2

        self.list_of_labels = [] # initialize list of labels

        if label:
            self.add_label(label, border_color = label_border_color, background_color = label_background_color)
            
        if not edge_id:
            edge_id = "%s_%s" % (node1, node2)
        self.edge_id = str(edge_id)

        if source_label is not None:
            self.add_label(source_label, model_name="six_pos", model_position="shead", preferred_placement="source_on_edge",
            border_color=label_border_color, background_color = label_background_color)

        if target_label is not None:
            self.add_label(source_label, model_name="six_pos", model_position="shead", preferred_placement="source_on_edge",
            border_color=label_border_color, background_color = label_background_color)


        checkValue("arrowhead", arrowhead, Edge.arrow_types)
        self.arrowhead = arrowhead

        checkValue("arrowfoot", arrowfoot, Edge.arrow_types)
        self.arrowfoot = arrowfoot

        checkValue("line_type", line_type, line_types)
        self.line_type = line_type

        self.color = color
        self.width = width

        self.description = description
        self.url = url

        # Handle Edge Custom Properties
        for name, definition in Edge.custom_properties_defs.items():
            if custom_properties:
                for k, v in custom_properties.items():
                    if k not in Edge.custom_properties_defs:
                        raise RuntimeWarning("key %s not recognised" % k)
                    if name == k:
                        setattr(self, name, custom_properties[k])
                        break
                else:
                    setattr(self, name, definition.default_value)
            else:
                setattr(self, name, definition.default_value)

    def add_label(self, label_text, **kwargs):
        pass

    def convert(self):
        pass
    @classmethod
    def set_custom_properties_defs(cls, custom_property):
        pass


class Graph:
    def __init__(self, directed="directed", graph_id="G"):

        self.nodes = {}
        self.edges = {}
        self.num_edges = 0

        self.directed = directed
        self.graph_id = graph_id
        self.existing_entities = {self.graph_id: self}

        self.groups = {}

        self.custom_properties = []

        self.graphml = ""

    def construct_graphml(self):
        # xml = ET.Element("?xml", version="1.0", encoding="UTF-8", standalone="no")

        pass

    def write_graph(self, filename, pretty_print=False):
        pass

    def get_graph(self):
        pass

    def add_node(self, node_name, **kwargs):
        pass

    def add_edge(self,  node1_name, node2_name, **kwargs):
        # pass node names, not actual node objects

        pass

    def add_group(self, group_id, **kwargs):
        pass

    def define_custom_property(self, scope, name, property_type, default_value):
        pass
