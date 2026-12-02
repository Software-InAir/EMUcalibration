import sys
import time
from datetime import datetime

import pyvisa
from PyQt6.QtCore import pyqtSignal, Qt, QObject, pyqtSlot
from PyQt6.QtWidgets import QMainWindow, QLabel, QWidget, QVBoxLayout, QPushButton, QHBoxLayout, \
    QSpacerItem, QLineEdit, QDialog, QRadioButton

import requests

USE_INSTRUMENT = True


if USE_INSTRUMENT:
    try:
        global rm
        rm = pyvisa.ResourceManager()

        # Potentially add an ID input field here (if this is to be expanded shop wide)
        global my_instrument1
        my_instrument1 = rm.open_resource(f'GPIB0::12::INSTR')

        global my_instrument2
        my_instrument2 = rm.open_resource(f'GPIB0::1::INSTR')

        global serial
        serial = my_instrument1.query('ADDRESS?')

        global run
        run = {
            "date": datetime.today().strftime("%Y-%m-%d"),
            "serial": serial,
        }
        print(run["date"])
        print(run["serial"])
    except Exception as e:
        print(f"Error as: {e}")



API_URL = "http://100.125.162.5:8000/readings"

voltageActive = False
currentActive = False
allActive = False


'''
class AmrelSelection(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Amrel PPS-35-2D")
        self.setFixedSize(800, 300)


        self.contentLayout = QVBoxLayout()


        self.contentLayout.addStretch(1)


        self.label = QLabel("Please enter the address located on the front of the\n"
                            "Amrel that is to be calibrated.")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.contentLayout.addWidget(self.label)

        self.buttonSpacer = QSpacerItem(0,20)
        self.contentLayout.addSpacerItem(self.buttonSpacer)




        self.input = QLineEdit()
        self.input.setFixedWidth(200)
        self.input.setPlaceholderText("...Enter unit GPIB address")
        self.contentLayout.addWidget(self.input, alignment=Qt.AlignmentFlag.AlignCenter)


        self.confirm = QPushButton("Confirm")
        self.confirm.setFixedWidth(100)
        self.confirm.setFixedHeight(50)
        self.confirm.setStyleSheet(
            "font-size: 12px;"
            "background-color: rgb(0, 200, 50);"
            "color: rgb(255, 255, 255);")
        self.confirm.clicked.connect(self.SetDeviceAddress)
        self.contentLayout.addWidget(self.confirm, alignment=Qt.AlignmentFlag.AlignCenter)


        self.contentLayout.addStretch(1)

        self.setLayout(self.contentLayout)

    def SetDeviceAddress(self):
        global address
        address = self.input.text()
        print(f"Set device to: {address}")
        USE_INSTRUMENT = True
        if USE_INSTRUMENT:
            try:
                global rm
                rm = pyvisa.ResourceManager()

                # Potentially add an ID input field here (if this is to be expanded shop wide)
                global my_instrument1
                my_instrument1 = rm.open_resource(f'GPIB0::{address}::INSTR')

                global serial
                serial = my_instrument1.query('ADDRESS?')

                global run
                run = {
                    "date": datetime.today().strftime("%Y-%m-%d"),
                    "serial": serial,
                }
                print(run["date"])
                print(run["serial"])
            except Exception as e:
                print(f"Error as: {e}")
        try:
            self.close()
            self.mainWindow = PPS()
            self.mainWindow.show()
        except Exception as e2:
            print(f"error: {e2}")

'''


class PPS(QMainWindow):
    def __init__(self):
        super().__init__()



        self.currentCalibration = ""
        self.serial = ""
        self.param1 = ""
        self.param2 = ""
        self.param3 = ""


        self.setWindowTitle("Amrel PPS-35-2D")
        self.setFixedSize(1280, 635)

        self.on = 0

        self.amrel = QWidget()
        self.setCentralWidget(self.amrel)

        self.amrelLayout = QVBoxLayout()

        self.amrelLayout.addStretch(1)

        self.calibrationButton = QPushButton("Run Calibration Procedure")
        self.calibrationButton.setFixedWidth(400)
        self.calibrationButton.setFixedHeight(150)
        self.calibrationButton.setStyleSheet(
                                             "font-size: 24px;"
                                         "background-color: rgb(0, 200, 50);"
                                         "color: rgb(255, 255, 255);")
        self.calibrationButton.clicked.connect(self.CalibrationButton)
        self.amrelLayout.addWidget(self.calibrationButton, alignment=Qt.AlignmentFlag.AlignCenter)



        self.backButton = QPushButton("Home")
        self.backButton.setFixedWidth(400)
        self.backButton.setFixedHeight(150)
        self.backButton.setStyleSheet(""
                                      "font-size: 24px;"
                                         "background-color: rgb(200, 0, 50);"
                                         "color: rgb(255, 255, 255);")
        self.backButton.clicked.connect(self.Home)
        self.amrelLayout.addWidget(self.backButton, alignment=Qt.AlignmentFlag.AlignCenter)

        self.amrelLayout.addStretch(1)

        self.amrel.setLayout(self.amrelLayout)

    def CalibrationButton(self):
        self.close()
        self.calibration = CalibrationProcedure()
        self.calibration.exec()

    def PostCalibration(self, serial, a, b, c, date):
        payload = {
            #Design payload for updated calibration where necessary.
            #Create SQL table
            #Create API endpoint
        }

        try:
            response = requests.post(API_URL, json=payload, timeout=5)
            response.raise_for_status()
            print("Calibration upload successfully!")
            return True

        except requests.RequestException as e:
            print(f"Calubration upload failed: {e}")
            return False

    def WriteCalibrationData(self):
        try:
            lines = []
            self.Calibrations = []
            today = datetime.today()

            with open("Calibrations", 'a') as outfile:
                outfile.write(
                    f"S/N,{self.serial},Parameter 1,{self.param1},Parameter 2,{self.param2},Parameter 3,{self.param3},Date,{today}\n"
                    # Design this based on the *IDN? returns for device
                    )
                outfile.close()

            with open("Calibrations", 'r') as file:
                for line in file:
                    line.strip("")
                    current = line.split(',')
                    lines.append(line)

                for line in lines:
                    sweetbabyjesus = line.split(",")
                    print(sweetbabyjesus[1])
                    if self.serial in sweetbabyjesus[1]:
                        print(sweetbabyjesus[9])
                        self.Calibrations.append(sweetbabyjesus[9])
                print(self.Calibrations)
                self.currentCalibration = max(self.Calibrations)
                print(f"The most recent calibration date is: {self.currentCalibration}")
                print("Fingers crossed.")
                file.close()

            with open("TestStandParameters/VoltageCalibrations", 'r') as file:
                for line in file:
                    thankyoulord = line.split(",")
                    if self.currentCalibration in thankyoulord[9]:
                        self.calibratedparam1 = thankyoulord[3]
                        self.calibratedparam2 = thankyoulord[5]
                        self.calibratedparam3 = thankyoulord[7]
                file.close()

            self.PostCalibration(self.serial, self.calibratedparam1, self.calibratedparam2, self.calibratedparam3,
                                 today)

            print(self.calibratedparam1)
            print(self.calibratedparam2)
            print(self.calibratedparam3)
            print("Amen.")

        except Exception as e:
            print(f"error: {e}")

    def Home(self):
        self.close()


class CalibrationProcedure(QDialog):
    def __init__(self):
        super().__init__()

        self.windowTitle = "Amrel PPS Calibration Procedure"
        self.setFixedSize(1280, 635)

        self.contentLayout = QVBoxLayout()
        self.calibrationLayout = QHBoxLayout()
        self.radioLayout = QVBoxLayout()


        self.contentLayout.addStretch(1)
        self.contentLayout.addLayout(self.calibrationLayout)

        self.calibrationLayout.addStretch(1)

        self.promptLabel = QLabel("Select a Calibration Procedure:")
        self.promptLabel.setStyleSheet("""
                                     font-size: 18px
         """)
        self.promptLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.calibrationLayout.addWidget(self.promptLabel)

        self.calibrationLayout.addLayout(self.radioLayout)


        self.radioLayout.addStretch(1)

        self.allCalibration = QRadioButton("All Calibrations")
        self.radioLayout.addWidget(self.allCalibration)

        self.voltageCalibration = QRadioButton("Voltage Calibration")
        self.radioLayout.addWidget(self.voltageCalibration)

        self.currentCalibration = QRadioButton("Current Calibration")
        self.radioLayout.addWidget(self.currentCalibration)

        self.radioLayout.addStretch(1)


        self.buttonSpacer = QSpacerItem(0, 40)
        self.contentLayout.addItem(self.buttonSpacer)

        self.buttonLayout = QHBoxLayout()
        self.contentLayout.addLayout(self.buttonLayout)

        self.calibrationLayout.addStretch(1)

        self.buttonLayout.addStretch(1)

        self.continueButton = QPushButton("Continue")
        self.continueButton.setFixedWidth(75)
        self.continueButton.setFixedHeight(50)
        self.continueButton.setStyleSheet(""
                                          "background-color: rgb(0, 200, 50);"
                                          "color: rgb(255, 255, 255);")
        self.continueButton.clicked.connect(self.ContinueButtonClicked)
        self.buttonLayout.addWidget(self.continueButton)

        self.backButton = QPushButton("Back")
        self.backButton.setFixedWidth(75)
        self.backButton.setFixedHeight(50)
        self.backButton.setStyleSheet(""
                                      "background-color: rgb(200, 0, 50);"
                                      "color: rgb(255, 255, 255);")
        self.backButton.clicked.connect(self.BackButtonClicked)
        self.buttonLayout.addWidget(self.backButton)

        self.buttonLayout.addStretch(1)

        self.contentLayout.addStretch(1)

        self.setLayout(self.contentLayout)

    def ContinueButtonClicked(self):
        try:
            self.close()

            if self.allCalibration.isChecked():
                global allActive
                allActive = True
                self.allCalActive = VoltageCal()
                self.allCalActive.exec()

            if self.voltageCalibration.isChecked():
                global voltageActive
                voltageActive = True
                self.voltageCal = VoltageCal()
                self.voltageCal.exec()
            if self.currentCalibration.isChecked():
                global currentActive
                currentActive = True
                self.currentCal = CurrentCal()
                self.currentCal.exec()
        except Exception as e:
            print(f"Continue error: {e}")

    def BackButtonClicked(self):
        self.close()


class VoltageCal(QDialog):
    def __init__(self):
        super().__init__()

        self.windowTitle = "Amrel Voltage Calibration"
        self.setFixedSize(800, 500)

        self.contentLayout = QVBoxLayout()

        self.contentLayout.addStretch(1)


        self.promptLabel = QLabel("To begin voltage calibration,\n "
                                  "ensure that all loads are disconnected from the power supply.\n\n"
                                  "Connect the provided calibration leads to the HI and LO inputs of the DMM.\n\n"
                                  "These leads should already be connected to the S- and S+ terminals for both\n"
                                  "channels of the supply.\n"                             
                                  "")
        self.promptLabel.setStyleSheet("""
                                    font-size: 18px
        """)
        self.promptLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.contentLayout.addWidget(self.promptLabel)

        self.textSpacer = QSpacerItem(0, 30)
        self.contentLayout.addItem(self.textSpacer)

        self.actionLabel = QLabel("Select continue to proceed to calibration.")
        self.actionLabel.setStyleSheet("""
                                            font-size: 18px;
                                            font-weight: bold;
                """)
        self.actionLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.contentLayout.addWidget(self.actionLabel)

        self.buttonSpacer = QSpacerItem(0, 40)
        self.contentLayout.addItem(self.buttonSpacer)

        self.buttonLayout = QHBoxLayout()
        self.contentLayout.addLayout(self.buttonLayout)

        self.buttonLayout.addStretch(1)

        self.measureButton = QPushButton("Continue")
        self.measureButton.setFixedWidth(75)
        self.measureButton.setFixedHeight(50)
        self.measureButton.setStyleSheet(""
                                         "background-color: rgb(0, 200, 50);"
                                         "color: rgb(255, 255, 255);")
        self.measureButton.clicked.connect(self.MeasureButtonClicked)
        self.buttonLayout.addWidget(self.measureButton)


        self.buttonLayout.addStretch(1)

        self.contentLayout.addStretch(1)


        self.setLayout(self.contentLayout)

    def MeasureButtonClicked(self):
        if USE_INSTRUMENT:

#--------------------------------------------------- Shorted 200 mv range
            try:

                my_instrument1.write("VSET2 24")
                my_instrument1.write("ISET2 1.2")
                my_instrument1.write("CALCHNL2")
                #my_instrument1.write("OUTP2")

                time.sleep(3)



                my_instrument2.write("F1R5S0T0Y0B0?")
                my_instrument2.read()
                self.offset = float(my_instrument2.read().strip())
                print(self.offset)
                my_instrument2.write(f"VOFF {self.offset}")

                time.sleep(2)

                self.fullscaleVoltage = my_instrument2.write("F1R5S0T0Y0B0?")
                print(self.fullscaleVoltage)
                my_instrument2.write(f"VSF {self.fullscaleVoltage}")


            except Exception as e:
                print(f"GPIB Error: {e}")

            """
            self.dc_1_reading = float(my_instrument1.read().strip())

            run["dc_200mv_short_slow_v"] = self.dc_1_reading
            if -3e-6 <= self.dc_1_reading <= 3e-6:
                run["dc_200mv_short_slow_v_result"] = "PASS"
            else:
                run["dc_200mv_short_slow_v_result"] = "FAIL"

            my_instrument1.write("F1R1S1T0Y0B0?")
            my_instrument1.read()
            my_instrument1.write("B1?")
            self.dc_1_reading = float(my_instrument1.read().strip())

            run["dc_200mv_short_medium_v"] = self.dc_1_reading
            if -5e6 <= self.dc_1_reading <= 5e-6:
                run["dc_200mv_short_medium_v_result"] = "PASS"
            else:
                run["dc_200mv_short_medium_v_result"] = "FAIL"

            if allActive:
                self.close()
                self.currentCal= CurrentCal()
                self.currentCal.exec()
            else:
                self.close()
                self.complete= Complete()
                self.complete.exec()
        else:
            self.close()
            self.error = Error()
            self.error.exec()
            """


class CurrentCal(QDialog):
    def __init__(self):
        super().__init__()

        self.windowTitle = "Amrel Current Calibration"
        self.setFixedSize(800, 300)

        self.contentLayout = QVBoxLayout()

        self.contentLayout.addStretch(1)


        self.promptLabel = QLabel("Something about a shunt resistor.")
        self.promptLabel.setStyleSheet("""
                                    font-size: 18px
        """)
        self.promptLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.contentLayout.addWidget(self.promptLabel)

        self.textSpacer = QSpacerItem(0, 30)
        self.contentLayout.addItem(self.textSpacer)

        self.actionLabel = QLabel("Click this thing.")
        self.actionLabel.setStyleSheet("""
                                            font-size: 18px;
                                            font-weight: bold;
                """)
        self.actionLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.contentLayout.addWidget(self.actionLabel)

        self.buttonSpacer = QSpacerItem(0, 40)
        self.contentLayout.addItem(self.buttonSpacer)

        self.buttonLayout = QHBoxLayout()
        self.contentLayout.addLayout(self.buttonLayout)

        self.buttonLayout.addStretch(1)

        self.measureButton = QPushButton("Measure")
        self.measureButton.setFixedWidth(75)
        self.measureButton.setFixedHeight(50)
        self.measureButton.setStyleSheet(""
                                         "background-color: rgb(0, 200, 50);"
                                         "color: rgb(255, 255, 255);")
        self.measureButton.clicked.connect(self.MeasureButtonClicked)
        self.buttonLayout.addWidget(self.measureButton)


        self.buttonLayout.addStretch(1)

        self.contentLayout.addStretch(1)


        self.setLayout(self.contentLayout)

    def MeasureButtonClicked(self):
        if USE_INSTRUMENT:

#--------------------------------------------------- Shorted 200 mv range

            my_instrument1.write("F1R1S0T0Y0B0?")
            my_instrument1.read()
            my_instrument1.write("B1?")
            self.dc_1_reading = float(my_instrument1.read().strip())

            run["dc_200mv_short_slow_v"] = self.dc_1_reading
            if -3e-6 <= self.dc_1_reading <= 3e-6:
                run["dc_200mv_short_slow_v_result"] = "PASS"
            else:
                run["dc_200mv_short_slow_v_result"] = "FAIL"

            my_instrument1.write("F1R1S1T0Y0B0?")
            my_instrument1.read()
            my_instrument1.write("B1?")
            self.dc_1_reading = float(my_instrument1.read().strip())

            run["dc_200mv_short_medium_v"] = self.dc_1_reading
            if -5e6 <= self.dc_1_reading <= 5e-6:
                run["dc_200mv_short_medium_v_result"] = "PASS"
            else:
                run["dc_200mv_short_medium_v_result"] = "FAIL"

            my_instrument1.write("F1R1D1S2T0Y0B0?")
            my_instrument1.read()
            my_instrument1.write("B1?")
            my_instrument1.write("D0?")


            self.close()
            self.complete = Complete()
            self.complete.exec()
        else:
            self.close()
            self.error = Error()
            self.error.exec()

class Complete(QDialog):
    def __init__(self):
        super().__init__()

        self.windowTitle = "Calibration Complete"
        self.setFixedSize(800, 300)

        self.contentLayout = QVBoxLayout()

        self.contentLayout.addStretch(1)

        self.promptLabel = QLabel("The calibration procedure has been completed.")
        self.promptLabel.setStyleSheet("""
                                            font-size: 18px
                """)
        self.promptLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.contentLayout.addWidget(self.promptLabel)

        self.textSpacer = QSpacerItem(0, 30)
        self.contentLayout.addItem(self.textSpacer)

        self.buttonSpacer = QSpacerItem(0, 40)
        self.contentLayout.addItem(self.buttonSpacer)

        self.buttonLayout = QHBoxLayout()
        self.contentLayout.addLayout(self.buttonLayout)

        self.buttonLayout.addStretch(1)

        self.homeButton = QPushButton("Home")
        self.homeButton.setFixedWidth(75)
        self.homeButton.setFixedHeight(50)
        self.homeButton.setStyleSheet(""
                                         "background-color: rgb(0, 200, 50);"
                                         "color: rgb(255, 255, 255);")
        self.homeButton.clicked.connect(self.Home)
        self.buttonLayout.addWidget(self.homeButton)

        self.buttonLayout.addStretch(1)

        self.contentLayout.addStretch(1)

        self.setLayout(self.contentLayout)


class Error(QDialog):
    def __init__(self):
        super().__init__()

        self.windowTitle = "Error"
        self.setFixedSize(800, 300)

        self.contentLayout = QVBoxLayout()

        self.contentLayout.addStretch(1)

        self.promptLabel = QLabel("Their was an error during calibration.")
        self.promptLabel.setStyleSheet("""
                                                    font-size: 18px
                        """)
        self.promptLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.contentLayout.addWidget(self.promptLabel)

        self.textSpacer = QSpacerItem(0, 30)
        self.contentLayout.addItem(self.textSpacer)

        self.buttonSpacer = QSpacerItem(0, 40)
        self.contentLayout.addItem(self.buttonSpacer)

        self.buttonLayout = QHBoxLayout()
        self.contentLayout.addLayout(self.buttonLayout)

        self.buttonLayout.addStretch(1)

        self.homeButton = QPushButton("Home")
        self.homeButton.setFixedWidth(75)
        self.homeButton.setFixedHeight(50)
        self.homeButton.setStyleSheet(""
                                      "background-color: rgb(0, 200, 50);"
                                      "color: rgb(255, 255, 255);")
        self.homeButton.clicked.connect(self.Home)
        self.buttonLayout.addWidget(self.homeButton)

        self.buttonLayout.addStretch(1)

        self.contentLayout.addStretch(1)

        self.setLayout(self.contentLayout)

class Home(QDialog):
    def __init__(self):
        super().__init__()
        self.close()








if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    window = PPS()
    window.show()
    sys.exit(app.exec())