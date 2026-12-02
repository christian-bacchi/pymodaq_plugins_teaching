import numpy as np
from pymodaq_data import DataCalculated

from pymodaq_utils.utils import ThreadCommand
from pymodaq_data.data import DataToExport, Axis
from pymodaq_gui.parameter import Parameter

from pymodaq.control_modules.viewer_utility_classes import DAQ_Viewer_base, comon_parameters, main
from pymodaq.utils.data import DataFromPlugins

from pymodaq_plugins_mockexamples.daq_viewer_plugins.plugins_2D.daq_2Dviewer_BSCamera import DAQ_2DViewer_BSCamera

from pymodaq_plugins_teaching.hardware.beam import beam_properties

# TODO:
# (1) change the name of the following class to DAQ_2DViewer_TheNameOfYourChoice
# (2) change the name of this file to daq_2Dviewer_TheNameOfYourChoice ("TheNameOfYourChoice" should be the SAME
#     for the class name and the file name.)
# (3) this file should then be put into the right folder, namely IN THE FOLDER OF THE PLUGIN YOU ARE DEVELOPING:
#     pymodaq_plugins_my_plugin/daq_viewer_plugins/plugins_2D


class DAQ_2DViewer_BeamProfiler(DAQ_2DViewer_BSCamera):
    """ Instrument plugin class for a 2D viewer.
    
    This object inherits all functionalities to communicate with PyMoDAQ’s DAQ_Viewer module through inheritance via
    DAQ_Viewer_base. It makes a bridge between the DAQ_Viewer module and the Python wrapper of a particular instrument.

    TODO Complete the docstring of your plugin with:
        * The set of instruments that should be compatible with this instrument plugin.
        * With which instrument it has actually been tested.
        * The version of PyMoDAQ during the test.
        * The version of the operating system.
        * Installation instructions: what manufacturer’s drivers should be installed to make it run?

    Attributes:
    -----------
    controller: object
        The particular object that allow the communication with the hardware, in general a python wrapper around the
         hardware library.
         
    # TODO add your particular attributes here if any

    """



    def grab_data(self, Naverage=1, **kwargs):
        """Start a grab from the detector

        Parameters
        ----------
        Naverage: int
            Number of hardware averaging (if hardware averaging is possible, self.hardware_averaging should be set to
            True in class preamble and you should code this implementation)
        kwargs: dict
            others optionals arguments
        """
        dte = self.average_data(Naverage)
        dwa = dte[0]
        data_array = dwa[0]

        x, y, d_major, d_minor, phi = beam_properties(data_array)
        dc_pos = DataCalculated(name='BeamParams_pos',
                        data=[np.atleast_1d(x),np.atleast_1d(y)],
                        labels=['x','y'],
                        units='um')
        dc_d = DataCalculated(name='BeamParams_d',
                        data=[np.atleast_1d(d_major),np.atleast_1d(d_minor)],
                        labels=['d_major','d_minor'],
                        units='um')

        dc_phi = DataCalculated(name='BeamParams_phi',
                              data=[np.atleast_1d(phi)*180/np.pi],
                              labels=['phi'],
                              units='deg')

        dte.append(dc_pos)
        dte.append(dc_d)
        dte.append(dc_phi)

        self.dte_signal.emit(dte)




if __name__ == '__main__':
    main(__file__)
