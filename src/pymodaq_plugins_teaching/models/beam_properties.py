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


class DataMixerModelBeamProperties(DataMixerModel):

    params = [{'title':'XY','name':'xy','type':'bool','value':True},
              {'title':'D','name':'d','type':'bool','value':True},
              {'title':'phi','name':'phi','type':'bool','value':True}]
    def process_dte(self, dte: DataToExport):
        dte_processed = DataToExport('computed')
        data_array = dte[0][0]
        x, y , dM, dm, phi = beam_properties(data_array)
        dc_pos = DataCalculated(name='BeamParams_pos',
                                data=[np.atleast_1d(x), np.atleast_1d(y)],
                                labels=['x', 'y'],
                                units='um')
        dc_d = DataCalculated(name='BeamParams_d',
                              data=[np.atleast_1d(dM), np.atleast_1d(dm)],
                              labels=['d_major', 'd_minor'],
                              units='um')

        dc_phi = DataCalculated(name='BeamParams_phi',
                                data=[np.atleast_1d(phi) * 180 / np.pi],
                                labels=['phi'],
                                units='deg')

        if self.settings.child('xy').value():
            dte_processed.append(dc_pos)
        if self.settings.child('d').value():
            dte_processed.append(dc_d)
        if self.settings.child('phi').value():
            dte_processed.append(dc_phi)

        return dte_processed


