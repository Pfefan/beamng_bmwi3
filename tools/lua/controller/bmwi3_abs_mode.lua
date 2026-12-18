local M = {}
M.type = "auxiliary"

local origABS = {}
local anyOrigABS = false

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

local function setParameters(parameters)
  if type(parameters) ~= "table" then return end
  if parameters.absEnabled ~= nil then
    applyABS(parameters.absEnabled == true)
  end
end

local function reset()
  applyABS(true)
end

local function init()
  origABS = {}
  anyOrigABS = false
  if wheels and wheels.wheels then
    for _, w in pairs(wheels.wheels) do
      if w.name then
        local has = (w.hasABS or w.enableABS) and true or false
        origABS[w.name] = has
        if has then anyOrigABS = true end
      end
    end
  end
end

M.init = init
M.reset = reset
M.setParameters = setParameters

return M
