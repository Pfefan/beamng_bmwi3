local M = {}
M.type = "auxiliary"

local origABS = {}
local anyOrigABS = false
local rearMotor = nil
local origMaxRegenTorque = nil
local origMaxWantedRegenTorque = nil
local regenEnabled = true
local ecoLevel = 0       -- 0 = Comfort, 1 = ECO PRO (130 km/h), 2 = ECO PRO+ (90 km/h)
local softCapKmh = 0     -- 0 = none, 130 = ECO PRO, 90 = ECO PRO+
local kickdownLatched = false
local quickAccessRegistered = false
local smoothAutoBrk = 0.0

local ECO_MODES = {
  [0] = { cap = 0,   label = "Comfort",              short = "COMFORT",  color = "238BE6", ring = 0.0 },
  [1] = { cap = 130, label = "ECO PRO (130 km/h)",   short = "ECO PRO",  color = "1CA9E6", ring = 0.5 },
  [2] = { cap = 90,  label = "ECO PRO+ (90 km/h)",   short = "ECO PRO+", color = "00C8FF", ring = 1.0 },
}

local function updateSimpleControlButtons()
  local cfg = ECO_MODES[ecoLevel] or ECO_MODES[0]
  local spc = extensions and extensions.ui_simplePowertrainControl
  if spc and spc.setButton then
    local ok, err = pcall(
      spc.setButton,
      "bmwi3_eco",
      cfg.short,
      "powertrain_motor_electric",
      cfg.color,
      nil,
      "controller.getControllerSafe('bmwi3_abs_mode').cycleEcoMode()"
    )
    if not ok then
      log("W", "bmwi3_abs_mode", "setButton failed: " .. tostring(err))
    end
  end
end

local function syncEcoUI(announce)
  local cfg = ECO_MODES[ecoLevel] or ECO_MODES[0]
  if electrics and electrics.values then
    electrics.values.bmwi3_ecoMode = ecoLevel
  end
  updateSimpleControlButtons()
  if announce and guihooks and guihooks.message then
    guihooks.message("Drive Mode: " .. cfg.label, 3, "vehicle.bmwi3.ecomode")
  end
end

local function applyABS(enabled)
  if not anyOrigABS then return end
  if wheels and wheels.wheels then
    for _, w in pairs(wheels.wheels) do
      if w.name and origABS[w.name] then
        w.hasABS = enabled
        w.enableABS = enabled
      end
    end
  end
  if wheels and wheels.setABSBehavior then
    wheels.setABSBehavior(enabled and "realistic" or "off")
  end
  if electrics and electrics.values then
    electrics.values.hasABS = enabled and 1 or 0
  end
end

local function applyRegen(enabled)
  regenEnabled = enabled
  if not rearMotor and powertrain and powertrain.getDevice then
    rearMotor = powertrain.getDevice("rearMotor")
    if rearMotor then
      origMaxRegenTorque = rearMotor.maxRegenTorque
      origMaxWantedRegenTorque = rearMotor.maxWantedRegenTorque
    end
  end
  if rearMotor then
    if enabled then
      if origMaxRegenTorque ~= nil then rearMotor.maxRegenTorque = origMaxRegenTorque end
      if origMaxWantedRegenTorque ~= nil then rearMotor.maxWantedRegenTorque = origMaxWantedRegenTorque end
    else
      rearMotor.maxRegenTorque = 0
      if rearMotor.maxWantedRegenTorque ~= nil then rearMotor.maxWantedRegenTorque = 0 end
      if rearMotor.instantMaxRegenTorque ~= nil then rearMotor.instantMaxRegenTorque = 0 end
    end
  end
  if electrics and electrics.values then
    electrics.values.regenStrength = enabled and 3 or 0
    if not enabled then electrics.values.regenThrottle = 0 end
  end
end

local function applyEco(level, capKmh, announce)
  local lvl = math.max(0, math.min(2, math.floor(tonumber(level) or 0)))
  local cfg = ECO_MODES[lvl] or ECO_MODES[0]
  ecoLevel = lvl
  softCapKmh = (capKmh ~= nil) and (tonumber(capKmh) or 0) or cfg.cap
  kickdownLatched = false
  if ecoLevel == 0 and rearMotor then
    rearMotor.torqueCoef = 1.0
  end
  syncEcoUI(announce == true)
end

local function setEcoMode(level, announce)
  applyEco(level, nil, announce ~= false)
end

local function cycleEcoMode()
  applyEco((ecoLevel + 1) % 3, nil, true)
end

local function registerQuickAccess()
  if quickAccessRegistered then return end
  local qa = core_quickAccess or (extensions and extensions.core_quickAccess)
  if not (qa and qa.addEntry) then return end
  quickAccessRegistered = true
  pcall(qa.addEntry, {
    level = "/powertrain/",
    generator = function(entries)
      local cfg = ECO_MODES[ecoLevel] or ECO_MODES[0]
      table.insert(entries, {
        title = "Drive Mode: " .. cfg.short,
        priority = 35,
        icon = "powertrain_motor_electric",
        color = "#" .. cfg.color,
        onSelect = function()
          cycleEcoMode()
          return {"reload"}
        end
      })
    end
  })
end

local function updateFixedStep(dt)
  local ev = electrics and electrics.values
  local spdKmh = math.abs((ev and ev.wheelspeed) or 0) * 3.6
  local thrIn = (ev and ev.throttle_input) or 0
  local brkIn = (ev and ev.brake_input) or 0

  if not regenEnabled then
    if ev then
      ev.regenThrottle = 0
      ev.regenStrength = 0
    end
    if rearMotor and rearMotor.instantMaxRegenTorque then
      rearMotor.instantMaxRegenTorque = 0
    end
    smoothAutoBrk = 0.0
  elseif ev and thrIn < 0.02 and brkIn < 0.02 then
    local curBrk = ev.brake or 0
    local inGear = (ev.gearIndex or 0) ~= 0
    local ignOn = (ev.ignitionLevel or 2) >= 2
    local regOn = (ev.regenStrength or 3) > 0
    if curBrk > 0.35 or not (inGear and ignOn and regOn) then
      -- Never slew-limit emergency braking (e.g. postCrashBrake) or apply one-pedal blend in Neutral / ignition off / regen 0
      smoothAutoBrk = curBrk
    else
      -- Smooth BMW i3 low-speed one-pedal brake-blending + slew-rate limiter on BeamNG's 0.00->0.30 auto-hold step.
      -- Eliminates the 5-second creep below 4 km/h and the -0.24g step jolt when auto-hold engages at 0.55 km/h.
      local blend = 0.0
      if spdKmh > 0.05 and spdKmh < 4.0 then
        blend = 0.08 * math.max(0.0, math.min(1.0, (4.0 - spdKmh) / 3.5))
      end
      local targetBrk = math.max(curBrk, blend)
      local maxStep = 0.40 * dt
      if targetBrk > smoothAutoBrk + maxStep then
        smoothAutoBrk = smoothAutoBrk + maxStep
      else
        smoothAutoBrk = targetBrk
      end
      ev.brake = smoothAutoBrk
    end
  else
    smoothAutoBrk = (ev and ev.brake) or 0.0
  end

  if rearMotor then
    if ecoLevel > 0 then

      -- Real BMW i3 kickdown detent: pushing past 96% overrides ECO pedal map & soft speed cap
      -- until driver lifts back below 85%.
      if thrIn >= 0.96 then
        kickdownLatched = true
      elseif thrIn < 0.85 then
        kickdownLatched = false
      end

      if kickdownLatched then
        rearMotor.torqueCoef = 1.0
      else
        local pedalCoef = (ecoLevel == 1) and (0.72 + 0.28 * thrIn) or (0.55 + 0.35 * thrIn)
        local capCoef = 1.0
        if softCapKmh > 0 and spdKmh > (softCapKmh - 4.0) then
          capCoef = math.max(0.0, math.min(1.0, (softCapKmh + 1.0 - spdKmh) / 5.0))
        end
        rearMotor.torqueCoef = pedalCoef * capCoef
      end
    elseif rearMotor.torqueCoef ~= 1.0 then
      rearMotor.torqueCoef = 1.0
    end
  end
end

local function setParameters(parameters)
  if type(parameters) ~= "table" then return end
  if parameters.absEnabled ~= nil then
    applyABS(parameters.absEnabled == true)
  end
  if parameters.regenEnabled ~= nil then
    applyRegen(parameters.regenEnabled == true)
  end
  if parameters.ecoLevel ~= nil or parameters.softCapKmh ~= nil then
    applyEco(parameters.ecoLevel or 0, parameters.softCapKmh)
  end
end

local function reset()
  smoothAutoBrk = 0.0
  applyABS(true)
  applyRegen(true)
  applyEco(0, 0, false)
end

local function init()
  origABS = {}
  anyOrigABS = false
  regenEnabled = true
  ecoLevel = 0
  softCapKmh = 0
  kickdownLatched = false
  smoothAutoBrk = 0.0
  if wheels and wheels.wheels then
    for _, w in pairs(wheels.wheels) do
      if w.name then
        local has = (w.hasABS or w.enableABS) and true or false
        origABS[w.name] = has
        if has then anyOrigABS = true end
      end
    end
  end
  rearMotor = powertrain and powertrain.getDevice and powertrain.getDevice("rearMotor") or nil
  if rearMotor then
    origMaxRegenTorque = rearMotor.maxRegenTorque
    origMaxWantedRegenTorque = rearMotor.maxWantedRegenTorque
    rearMotor.torqueCoef = 1.0
  end
  syncEcoUI(false)
end

local function initSecondStage()
  registerQuickAccess()
  syncEcoUI(false)
  local hasSpc = (extensions and extensions.ui_simplePowertrainControl and extensions.ui_simplePowertrainControl.setButton) ~= nil
  local hasQa = (core_quickAccess or (extensions and extensions.core_quickAccess)) ~= nil
  log("I", "bmwi3_abs_mode", string.format("ECO UI ready | spc=%s qa=%s", tostring(hasSpc), tostring(hasQa)))
end

M.init = init
M.initSecondStage = initSecondStage
M.reset = reset
M.setParameters = setParameters
M.updateFixedStep = updateFixedStep
M.updateSimpleControlButtons = updateSimpleControlButtons
M.setEcoMode = setEcoMode
M.cycleEcoMode = cycleEcoMode

return M
