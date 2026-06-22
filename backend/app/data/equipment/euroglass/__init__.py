from .eq_09_hantech_edge import EQUIPMENT as EQ09
from .eq_10_hantech_wash import EQUIPMENT as EQ10
from .eq_11_lizw2020 import EQUIPMENT as EQ11
from .eq_12_butyl_extruder import EQUIPMENT as EQ12
from .eq_13_desiccant import EQUIPMENT as EQ13
from .eq_14_vacuum_crane import EQUIPMENT as EQ14
from .eq_15_forel_ap import EQUIPMENT as EQ15
from .eq_16_forel_sr import EQUIPMENT as EQ16
from .eq_01_northglass import EQUIPMENT as EQ01
from .eq_02_bottero import EQUIPMENT as EQ02
from .eq_03_hantech_xc3ma import EQUIPMENT as EQ03
from .eq_04_hantech_hqx import EQUIPMENT as EQ04
from .eq_05_fisa_glass import EQUIPMENT as EQ05
from .eq_06_forel_line import EQUIPMENT as EQ06
from .eq_07_lizw2020_old import EQUIPMENT as EQ07
from .eq_08_manual_extruder import EQUIPMENT as EQ08

ALL_EQUIPMENT = {
    eq["id"]: eq
    for eq in [EQ01, EQ02, EQ03, EQ04, EQ05, EQ06, EQ07, EQ08,
               EQ09, EQ10, EQ11, EQ12, EQ13, EQ14, EQ15, EQ16]
}
