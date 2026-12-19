local M = {}
M.type = "auxiliary"

local origABS = {}
local anyOrigABS = false
local rearMotor = nil
local origMaxRegenTorque = nil
local origMaxWantedRegenTorque = nil
local regenEnabled = true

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

local function updateFixedStep(dt)
  if not regenEnabled then
    if electrics and electrics.values then
      electrics.values.regenThrottle = 0
      electrics.values.regenStrength = 0
    end
    if rearMotor and rearMotor.instantMaxRegenTorque then
      rearMotor.instantMaxRegenTorque = 0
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
end

local function reset()
  applyABS(true)
  applyRegen(true)
end

local function init()
  origABS = {}
  anyOrigABS = false
  regenEnabled = true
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
  end
end

M.init = init
M.reset = reset
M.setParameters = setParameters
M.updateFixedStep = updateFixedStep

return M
