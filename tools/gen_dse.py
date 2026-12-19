#!/usr/bin/env python3
"""Generates bmwi3_dse.jbeam: Driving & Safety Electronics (DSC yaw control, EV traction control, drive modes, AVAS)."""
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

JBEAM = """{
"bmwi3_DSE": {
    "information":{"authors":"bmwi3 project","name":"BMW i3 Driving & Safety Electronics (ABS / DSC / ARB / Drive Modes)","value":500},
    "slotType":"bmwi3_DSE",
    "slots":[
        ["type","default","description"],
        ["bmwi3_DSE_ABS","bmwi3_DSE_ABS","Anti-Lock Braking System (ABS)"],
        ["bmwi3_DSE_ESC","bmwi3_DSE_ESC","Dynamic Stability Control (DSC)"],
        ["bmwi3_DSE_TC","bmwi3_DSE_TC","EV Traction Control (ARB)"],
        ["bmwi3_DSE_drivemodes","bmwi3_DSE_drivemodes","Drive Modes"],
    ],
    "controller":[
        ["fileName"],
        ["drivingDynamics/CMU",{"name":"CMU"}],
        ["drivingDynamics/sensors/sensorHub"],
        ["drivingDynamics/sensors/virtualSensors",{"name":"sensors"}],
        ["drivingDynamics/sensors/vehicleData",{"name":"vehicleData"}],
        ["drivingDynamics/supervisors/components/motorTorqueControl",{"name":"motorTorqueControl"}],
        ["drivingDynamics/supervisors/components/brakeControl",{"name":"brakeControl"}],
        ["adaptiveBrakeLights"],
        ["postCrashBrake",{"brakeThreshold":60}],
        ["powerSteering",{"strengthFast":0.85,"strengthSlow":0.55,"speedSlow":2.0,"speedFast":25,"constantOffset":0}],
    ],
    "vehicleData":{
        "skewStiffnessFront":95000,
        "skewStiffnessRear":115000,
    },
},
"bmwi3_DSE_ABS": {
    "information":{"authors":"bmwi3 project","name":"BMW i3 MK100 4-Channel ABS","value":250},
    "slotType":"bmwi3_DSE_ABS",
    "pressureWheels":[
        ["name","hubGroup","group","node1:","node2:","nodeS","nodeArm:","wheelDir"],
        {"enableABS":true,"absHz":100},
    ],
},
"bmwi3_DSE_ABS_off": {
    "information":{"authors":"bmwi3 project","name":"ABS Disabled (Test)","value":0},
    "slotType":"bmwi3_DSE_ABS",
    "pressureWheels":[
        ["name","hubGroup","group","node1:","node2:","nodeS","nodeArm:","wheelDir"],
        {"enableABS":false},
    ],
},
"bmwi3_DSE_ESC": {
    "information":{"authors":"bmwi3 project","name":"BMW i3 Dynamic Stability Control (DSC)","value":250},
    "slotType":"bmwi3_DSE_ESC",
    "controller":[
        ["fileName"],
        ["drivingDynamics/supervisors/yawControl",{"name":"yawControl"}],
        ["drivingDynamics/supervisors/yawProviders/STMEstimate"],
    ],
    "brakeControl":{
        "yawControl":{
            "PIDSettings":[
                ["type","kP","kI","kD","integralInCoef","integralOutCoef"],
                ["yawAV",2.0,0.5,0.0,50,35],
                ["slipAngle",1.8,0.8,0.0,8,25],
            ],
            "yawAVThreshold":0.42,
            "slipAngleThreshold":0.11,
        },
    },
    "motorTorqueControl":{
        "useForYawControl":true,
        "yawControl":{
            "yawControlledMotors":["rearMotor"],
            "PIDSettings":[
                ["type","kP","kI","kD","integralInCoef","integralOutCoef"],
                ["yawAV",1.0,0.25,0.0,20,60],
                ["slipAngle",1.4,0.30,0.0,6,50],
            ],
            "yawAVThreshold":0.55,
            "slipAngleThreshold":0.14,
        },
    },
},
"bmwi3_DSE_TC": {
    "information":{"authors":"bmwi3 project","name":"BMW i3 EV Traction Control (ARB)","value":250},
    "slotType":"bmwi3_DSE_TC",
    "controller":[
        ["fileName"],
        ["drivingDynamics/supervisors/tractionControl",{"name":"tractionControl"}],
        ["drivingDynamics/supervisors/slipProviders/virtualSpeedSlip"],
    ],
    "tractionControl":{
        "tractionControlledMotors":["rearMotor"],
    },
    "motorTorqueControl":{
        "useForTractionControl":true,
        "tractionControl":{
            "wheelGroupSettings":[
                ["motorName","slipThreshold","kP","kI","kD","integralInCoef","integralOutCoef"],
                ["rearMotor",0.18,1.1,0.4,0.1,10,45],
            ],
        },
    },
    "brakeControl":{
        "useForTractionControl":true,
        "tractionControl":{
            "wheelGroupSettings":[
                ["motorName","slipThreshold","slipRangeThreshold","maxVelocity","kP","kI","kD","integralInCoef","integralOutCoef"],
                ["rearMotor",0.18,0.24,12,1.0,0.4,0,10,40],
            ],
        },
    },
},
"bmwi3_DSE_drivemodes": {
    "information":{"authors":"bmwi3 project","name":"BMW i3 DSC / Traction Modes (DSC On / DTC / Roller)","value":250},
    "slotType":"bmwi3_DSE_drivemodes",
    "controller":[
        ["fileName"],
        ["driveModes"],
        ["bmwi3_abs_mode",{"name":"bmwi3_abs_mode"}],
        ["AVAS"],
    ],
    "AVAS":{
        "forwardSoundEvent":"event:>Engine>Pedestrian Warning>Version_01",
        "reverseSoundEvent":"event:>Engine>Pedestrian Warning>Version_01",
        "forwardSoundNode:":["fb2"],
        "reverseSoundNode:":["rb2"],
        "warningMaxSpeed":7.0,
        "warningVolume":0.50,
    },
    "driveModes":{
        "enabledModes":["comfort","dtc","off"],
        "defaultMode":"comfort",
        "defaultSettings":[
            ["type"],
            ["controller",{"controllerName":"tractionControl","isEnabled":true}],
            ["controller",{"controllerName":"yawControl","isEnabled":true}],
            ["controller",{"controllerName":"motorTorqueControl","tractionControl":"default","yawControl":"default"}],
            ["controller",{"controllerName":"brakeControl","tractionControl":"default","yawControl":"default"}],
            ["controller",{"controllerName":"bmwi3_abs_mode","absEnabled":true,"regenEnabled":true}],
        ],
        "modes":{
            "comfort":{
                "name":"DSC On",
                "order":10,
                "settings":[
                    ["type"],
                    ["controller",{"controllerName":"gauges","modeName":"DSC","modeColor":"#238BE6"}],
                    ["simpleControlButton",{"buttonId":"dse","uiName":"DSC","icon":"powertrain_esc","color":"238BE6","offColor":"343434","offColorElectric":"dseWarningPulse"}],
                ],
            },
            "dtc":{
                "name":"DTC (Traction)",
                "order":20,
                "settings":[
                    ["type"],
                    ["controller",{"controllerName":"motorTorqueControl","tractionControl.isEnabled":true,"tractionControl.wheelGroupSettings.rearMotor.slipThreshold":0.28,"yawControl.isEnabled":true}],
                    ["controller",{"controllerName":"brakeControl","tractionControl.isEnabled":true,"tractionControl.wheelGroupSettings.rearMotor.slipThreshold":0.24,"yawControl.isEnabled":true,"yawControl.slipAngleThreshold":0.16,"yawControl.yawAVThreshold":0.60}],
                    ["controller",{"controllerName":"gauges","modeName":"DTC","modeColor":"#E6A223"}],
                    ["simpleControlButton",{"buttonId":"dse","uiName":"DTC","icon":"powertrain_esc","color":"E6A223","offColor":"343434","offColorElectric":"dseWarningPulse"}],
                ],
            },
            "off":{
                "name":"Dyno / Roller (DSC+ABS+Regen Off)",
                "order":30,
                "settings":[
                    ["type"],
                    ["controller",{"controllerName":"tractionControl","isEnabled":false}],
                    ["controller",{"controllerName":"yawControl","isEnabled":false}],
                    ["controller",{"controllerName":"motorTorqueControl"}],
                    ["controller",{"controllerName":"brakeControl"}],
                    ["controller",{"controllerName":"bmwi3_abs_mode","absEnabled":false,"regenEnabled":false}],
                    ["controller",{"controllerName":"gauges","modeName":"ROLLER","modeColor":"#545454"}],
                    ["simpleControlButton",{"buttonId":"dse","uiName":"ROLLER","icon":"powertrain_esc","color":"545454","offColor":"343434","offColorElectric":"dseWarningPulse"}],
                ],
            },
        },
    },
},
}
"""

open(f"{OUT}/bmwi3_dse.jbeam", 'w').write(JBEAM)
print("Generated bmwi3_dse.jbeam: DSC yawControl, EV tractionControl (ARB), Comfort/DTC/DSC Off drive modes, AVAS.")
