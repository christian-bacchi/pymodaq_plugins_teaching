"""Template of a standalone application, for applications that need NO instruments.

If your application drives instruments (actuators, detectors), write a Dashboard extension (CustomExt, see the
extensions folder) instead: it relies on the Dashboard's stable mechanisms to handle instruments (experiment and
state managers, modules manager...).
"""
from typing import cast

import numpy as np
from IPython.external.qt_for_kernel import QtCore
from pymodaq_data import DataCalculated
from pymodaq_gui.plotting.data_viewers import Viewer2D
from qtpy import QtWidgets

from pymodaq_gui import utils as gutils
from pymodaq_gui.utils.shared_ui import SharedUI
from pymodaq_gui.utils.widgets.window import make_window
from pymodaq_utils.config import GlobalConfig
from pymodaq_utils.logger import set_logger, get_module_name
from pymodaq_gui.utils.widgets.lcd import LCD
from pymodaq_plugins_teaching.hardware.beam import gaussian_beam_image
from pymodaq_plugins_teaching.hardware.beam import beam_properties
from pymodaq_data.data import DataDim

logger = set_logger(get_module_name(__file__))

# all the configurations (PyMoDAQ's packages and the one of your plugin package) are read from GlobalConfig, for
# instance: config('gui', 'style', 'theme')
config = GlobalConfig()


# todo: modify the name of this class to reflect its application and change the name in the main
# method at the end of the script
class CustomAppBeamProfiler(gutils.CustomApp):

    # todo: if you wish to create custom Parameter and corresponding widgets. These will be
    # automatically added as children of self.settings. Morevover, the self.settings_tree will
    # render the widgets in a Qtree. If you wish to see it in your app, add is into a Dock
    params = [
        {'title': 'beam params', 'name': 'beam_param', 'type': 'group', 'children': [
              {'title': 'Noise', 'name': 'noise', 'type': 'float', 'value': 100},
              {'title': 'Width', 'name': 'width', 'type': 'float', 'value': 20},
              {'title': 'Height', 'name': 'height', 'type': 'float', 'value': 40}]
         },
        {'title': 'Timer params', 'name': 'timer_param', 'type': 'group', 'children': [
              {'title': 'Interval', 'name': 'interval', 'type': 'int', 'value': 500,'suffix':'ms'}]
         }]

    def __init__(self, parent: gutils.DockArea):
        super().__init__(parent)

        self.timer = QtCore.QTimer()
        self.timer.setInterval(self.settings.child('timer_param', 'interval').value())
        self.timer.setSingleShot(False)
        self.timer.timeout.connect(self.generate_data)

        self.setup_ui()  # calls, in this order: setup_docks_and_widgets, setup_menus_and_toolbars,
        # setup_actions, connect_things and do_things_after_ui_setup

    def setup_docks_and_widgets(self):
        """Method to be subclassed to setup the docks layout

        Examples
        --------
        *>>>self.docks['ADock'] = gutils.Dock('ADock name')
        *>>>self.dockarea.addDock(self.docks['ADock'])
        *>>>self.docks['AnotherDock'] = gutils.Dock('AnotherDock name')
        *>>>self.dockarea.addDock(self.docks['AnotherDock'''], 'bottom', self.docks['ADock'])

        See Also
        --------
        pyqtgraph.dockarea.Dock
        """
        # todo: create docks and add them here to hold your widgets. Here the settings tree in a dock
        self.docks['settings'] = gutils.Dock('Settings')
        self.dockarea.addDock(self.docks['settings'])
        self.docks['settings'].addWidget(self.settings_tree)


        self.docks['beamproperties'] = gutils.Dock('BeamProperties')
        self.dockarea.addDock(self.docks['beamproperties'])
        lcd_container = QtWidgets.QWidget()
        self.lcd = LCD(
            parent=lcd_container,
            Nvals=5,  # Nombre de valeurs à afficher
            labels=['X', 'Y','d_major','d_minor','phi'],
            digits=5,  # Nombre de chiffres affichés
            show_graph=True # True pour afficher aussi un Viewer0D
        )
        self.docks['beamproperties'].addWidget(lcd_container)

        self.docks['viewer'] = gutils.Dock('Viewer2D')
        self.dockarea.addDock(self.docks['viewer'], 'right')
        widget = QtWidgets.QWidget()
        self.viewer = Viewer2D(widget)
        self.docks['viewer'].addWidget(widget)




    def setup_menus_and_toolbars(self, menubar: QtWidgets.QMenuBar = None):
        """Non mandatory method to be subclassed in order to create menus and toolbars

        It is called before setup_actions: only create the (empty) menus and toolbars here, the actions are created
        afterwards in setup_actions where they can be put in them, for instance:

        Examples
        --------
        *>>> self.add_menu('file', 'File', parent_menu=menubar)  # here
        *>>> self.add_toolbar('main', 'Main toolbar', self.mainwindow)  # here
        *>>> self.add_action('save', 'Save', 'save_as', "Save current data", menu='file', toolbar='main')  # in setup_actions

        See Also
        --------
        pymodaq_gui.managers.action_manager.ActionManager
        """
        # todo create the menus and toolbars of your app here (they will be populated by the actions of setup_actions)
        pass

    def setup_actions(self):
        """Method where to create actions to be subclassed

        Examples
        --------
        *>>> self.add_action('quit', 'Quit', 'close', "Quit program")
        *>>> self.add_action('grab', 'Grab', 'camera', "Grab from camera", checkable=True)
        *>>> self.add_action('load', 'Load', 'file_open', "Load target file (.h5, .png, .jpg) or data from camera"
            , checkable=False)
        *>>> self.add_action('save', 'Save', 'save_as', "Save current data", checkable=False)

        See Also
        --------
        ActionManager.add_action
        """
        # todo: replace this example action by yours
        self.add_action('snap', 'Snap', 'looks_one', tip='Generate 2D data')
        self.add_action('toggle_properties', 'ToggleProperties', 'blur_circular',
                        "Toggle properties",checkable=True,checked=True,icon_color=self.get_theme().red,
                        icon_checked_color=self.get_theme().green)
        self.add_action('grab', 'Grab', 'repeat', tip='Continuous grab',checkable=True)

    def connect_things(self):
        """Connect actions and/or other widgets signal to methods"""
        # todo: replace this example by your connections
        self.connect_action('snap', self.generate_data)
        self.connect_action('grab', self.start_stop_timer)

    def start_stop_timer(self):
        if self.is_action_checked('grab'):
            self.timer.start()
        else:
            self.timer.stop()

    def generate_data(self):
        data_array = gaussian_beam_image(noise=self.settings.child('beam_param', 'noise').value())
        dwa = DataCalculated(name='DataLaser',
                             dim=DataDim.Data2D,
                             data=[data_array],
                             labels=['Data'])
        self.viewer.show_data(dwa)

        if self.is_action_checked('toggle_properties'):
            beam_params = beam_properties(data_array)
            data_list = [np.atleast_1d(val) for val in beam_params]
            self.lcd.setvalues(data_list)

    def value_changed(self, param):
        """ Actions to perform when one of the param's value in self.settings is changed from the
        user interface

        For instance:
        if param.name() == 'do_something':
            if param.value():
                print('Do something')
                self.settings.child('main_settings', 'something_done').setValue(False)

        Parameters
        ----------
        param: (Parameter) the parameter whose value just changed
        """
        if param.name() == 'interval':
            self.timer.setInterval(param.value())


def main():
    from pymodaq_gui.qt_utils import mkQApp
    app = mkQApp('CustomApp')

    win, area = make_window(title='CustomApp')

    # todo: change the name here to be the same as your app class
    prog = CustomAppBeamProfiler(area)
    shared_ui = SharedUI(win)  # menus File, View, Tools, Help and the Quit action
    shared_ui.affect_application(prog)

    app.exec()


if __name__ == '__main__':
    main()
