import numpy as np

from pymodaq.extensions.data_mixer.model import DataMixerModel, np  # np will be used in method eval of the formula
from pymodaq_data import DataCalculated

from pymodaq_utils.math_utils import gauss1D, my_moment

from pymodaq_data.data import DataToExport, DataWithAxes
from pymodaq_gui.parameter import Parameter

from pymodaq.extensions.data_mixer.parser import (
    extract_data_names, split_formulae, replace_names_in_formula)


from scipy.signal import find_peaks

from pymodaq_plugins_teaching.hardware.beam import beam_properties


class DataMixerModelHarmonics(DataMixerModel):

    # params = [{'title':'XY','name':'xy','type':'bool','value':True},
    #           {'title':'D','name':'d','type':'bool','value':True},
    #           {'title':'phi','name':'phi','type':'bool','value':True}]
    def process_dte(self, dte: DataToExport):
        dte_processed = DataToExport('computed')
        data_array = dte[0][0]
        fft = np.abs(np.fft.fft(data_array))
        fft = np.fft.fftshift(fft)
        phi = np.angle(np.fft.fft(data_array))
        phi = np.fft.fftshift(phi)
        dc_abs = DataCalculated(name='fft',
                                data=[np.atleast_1d(fft)],
                                labels=['fft'],
                                units='Hz')
        dc_phi = DataCalculated(name='phi',
                                data=[np.atleast_1d(phi)],
                                labels=['phi'],
                                units='deg')

        dte_processed.append(dc_abs)
        dte_processed.append(dc_phi)

        return dte_processed


