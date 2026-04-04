from enum import Enum

class RelationType(int, Enum):
    Parent = 0
    Sibling = 1
    Spouse = 2



class GenderType(int, Enum):
    Male = 0
    Female = 1    