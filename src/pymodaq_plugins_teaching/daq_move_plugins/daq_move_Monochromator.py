
from typing import Union, List, Dict
from pymodaq.control_modules.move_utility_classes import (DAQ_Move_base, comon_parameters_fun,
                                                          main, DataActuatorType, DataActuator)
from pymodaq.control_modules.daq_move_ui.utils import UiType

from pymodaq_utils.utils import ThreadCommand  # object used to send info back to the main thread
from pymodaq_gui.parameter import Parameter


from pymodaq_plugins_teaching.hardware.spectrometer import Spectrometer





class DAQ_Move_Monochromator(DAQ_Move_base):
    """ Instrument plugin class for an actuator.
    
    This object inherits all functionalities to communicate with PyMoDAQ’s DAQ_Move module through inheritance via
    DAQ_Move_base. It makes a bridge between the DAQ_Move module and the Python wrapper of a particular instrument.

    Attributes:
    -----------
    controller: object
        The particular object that allow the communication with the hardware, in general a python wrapper around the
         hardware library.
         
    # TODO add your particular attributes here if any

    """
    is_multiaxes = True
    _axis_names: Union[List[str], Dict[str, int]] = ['Wavelength']
    _controller_units: Union[str, List[str]] = 'nm'
    _epsilons: Union[float, List[float]] = 0.1
    # _epsilons is the initial default value for the epsilon parameter allowing pymodaq to know if the controller reached
    # the target value. It is the developer responsibility to put here a meaningful value


    data_actuator_type = DataActuatorType.DataActuator  # keep this line: move_abs / move_rel receive a DataActuator (with
    # units) and get_actuator_value returns one. The default of the PyMoDAQ base class is DataActuatorType.float, only
    # kept for old plugins (a plain float in the axis unit is exchanged instead): do not remove this line, and do not
    # use DataActuatorType.float in a new plugin.


    ui_type = UiType.NONE  # should precise (force if possible) what should be the ui type to be used with this
    # actuator. If NONE, PyMoDAQ will use the default ui type (see preferences).
    has_encoder = True  # tell PyMoDAQ if this actuator is able to set an absolute position and read the controller
    # value. If False, you should consider having ui_type = UiType.RELATIVE


    params = [   # TODO for your custom plugin: elements to be added here as dicts in order to control your custom stage
                ] + comon_parameters_fun(axis_names=_axis_names)

    def ini_attributes(self):

        self.controller: Spectrometer = None

        #TODO declare here attributes you want/need to init with a default value
        pass

    def ini_stage(self, controller=None):
        """Actuator communication initialization

        Parameters
        ----------
        controller: (object)
            custom object of a PyMoDAQ plugin (Slave case). None if only one actuator by controller (Master case)

        Returns
        -------
        info: str
        initialized: bool
            False if initialization failed otherwise True
        """
        if self.is_master:  # is needed when controller is master
            self.controller = Spectrometer()  # TODO add the arguments for the instantiation
            initialized = self.controller.open_communication()  # todo
            # todo: enter here whatever is needed for your controller initialization and eventual
            #  opening of the communication channel
        else:
            self.controller = controller
            initialized = True

        info = "Whatever info you want to log"
        return info, initialized

    def close(self):
        """Terminate the communication protocol"""

        # only the master owns the controller (a slave must not close the shared one) and ini_stage/ini_detector may
        # have failed before creating it, so close can be called while self.controller is still None
        if self.is_master and self.controller is not None:
            self.controller.close_communication()  # when writing your own plugin replace this line

    def get_actuator_value(self) -> DataActuator:
        """Get the current value from the hardware with scaling conversion.

        Returns
        -------
        float: The position obtained after scaling conversion.
        """
        ## TODO for your custom plugin
        pos = DataActuator(data=self.controller.get_wavelength(),  # when writing your own plugin replace this line
                           units=self.axis_unit)
        pos = self.get_position_with_scaling(pos)
        return pos

    def user_condition_to_reach_target(self) -> bool:
        """ Implement a condition for exiting the polling mechanism and specifying that the
        target value has been reached

       Returns
        -------
        bool: if True, PyMoDAQ considers the target value has been reached
        """
        # TODO either delete this method if the usual polling is fine with you, but if need you can
        #  add here some other condition to be fullfilled either a completely new one or
        #  using or/and operations between the epsilon_bool and some other custom booleans
        #  for a usage example see DAQ_Move_brushlessMotor from the Thorlabs plugin
        return True

    def move_abs(self, value: DataActuator):
        """ Move the actuator to the absolute target defined by value

        Parameters
        ----------
        value: DataActuator
            Absolute target, with units. (With the backcompatibility DataActuatorType.float it would be a plain float,
            already expressed in the axis unit, but new plugins should not use it.)
        """

        value = self.check_bound(value)  #if user checked bounds, the defined bounds are applied here
        self.target_value = value
        value = self.set_position_with_scaling(value)  # apply scaling if the user specified one
        ## TODO for your custom plugin
        # IMPORTANT: the controller only understands its own units. Always send value.value(self.axis_unit), it returns
        # the magnitude expressed in the unit of this axis (the one of _controller_units, 'mm' here). PyMoDAQ already
        # converts the target to the axis unit before calling move_abs, but value.value() alone is just the magnitude
        # in whatever unit `value` carries (1 cm gives 1.0, not 10.0): value.value(self.axis_unit) guards against a
        # mistake, and keeps the plugin correct when move_abs is called from elsewhere with another unit.
        # (axis_unit is the unit of the current axis, axis_units the list/dict of the units of all the axes.)
        self.controller.set_wavelength(value.value(self.axis_unit),set_type='abs')  # when writing your own plugin replace this line
        self.emit_status(ThreadCommand('Update_Status', ['Some info you want to log']))

    def move_rel(self, value: DataActuator):
        """ Move the actuator to the relative target actuator value defined by value

        Parameters
        ----------
        value: DataActuator
            Relative displacement, with units (convert it with value.value(self.axis_unit) before sending it to the
            controller, see move_abs).
        """
        value = self.check_bound(self.current_value + value) - self.current_value
        self.target_value = value + self.current_value
        value = self.set_position_relative_with_scaling(value)

        ## TODO for your custom plugin
        # IMPORTANT: send value.value(self.axis_unit), not value.value(): the controller only understands its own units
        self.controller.set_wavelength(value.value(self.axis_unit),set_type='rel')  # when writing your own plugin replace this line
        self.emit_status(ThreadCommand('Update_Status', ['Some info you want to log']))

    def move_home(self):
        """Call the reference method of the controller

        Contrary to move_abs and move_rel, PyMoDAQ does not poll the position to know when the homing is finished.
        Whether this method blocks until the actuator is at home or only starts the homing (asynchronous), the plugin
        has to call self.move_done() when the homing process ends, otherwise PyMoDAQ keeps waiting for it.
        """

        ## TODO for your custom plugin
        self.controller.find_reference()  # when writing your own plugin replace this line
        self.emit_status(ThreadCommand('Update_Status', ['Some info you want to log']))
        self.move_done()  # blocking homing: call it here. Asynchronous homing: call it once the controller reports the end

    def stop_motion(self):
        """Stop the actuator and emits move_done signal"""

        ## TODO for your custom plugin
        self.controller.stop()  # when writing your own plugin replace this line
        self.emit_status(ThreadCommand('Update_Status', ['Some info you want to log']))

    def commit_settings(self, param: Parameter):
        """Apply the consequences of a change of value in the detector settings

        Parameters
        ----------
        param: Parameter
            A given parameter (within detector_settings) whose value has been changed by the user
        """
        ## TODO for your custom plugin
        if param.name() == 'axis':
            self.axis_unit = self.controller.your_method_to_get_correct_axis_unit()
            # do this only if you can and if the units are not known beforehand, for instance
            # if the motors connected to the controller are of different type (mm, µm, nm, , etc...)
            # see BrushlessDCMotor from the thorlabs plugin for an exemple

        elif param.name() == "a_parameter_you've_added_in_self.params":
           self.controller.your_method_to_apply_this_param_change()
        else:
            pass


if __name__ == '__main__':
    main(__file__)
