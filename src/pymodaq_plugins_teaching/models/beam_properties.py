import numpy as np

from pymodaq.extensions.data_mixer.model import DataMixerModel, np  # np will be used in method eval of the formula

from pymodaq_utils.math_utils import gauss1D, my_moment

from pymodaq_data.data import DataToExport, DataWithAxes
from pymodaq_gui.parameter import Parameter

from pymodaq.extensions.data_mixer.parser import (
    extract_data_names, split_formulae, replace_names_in_formula)


from scipy.signal import find_peaks



class DataMixerModelBeamProperties(DataMixerModel):

    def process_dte(self, dte: DataToExport):
        dte_processed = DataToExport('computed')

        return dte_processed


