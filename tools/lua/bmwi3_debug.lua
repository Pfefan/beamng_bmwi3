local M = {}

local nodeByName = {}
local spawnPos = {}
local beamByPair = {}
local refLen = {}
local motor = nil
local battery = nil

local initialized = false
local spawnAuditDone = false
local spawnTimer = 0
local summaryTimer = 0
local anomTimer = 0
local beamEventCount = 0
local brokenCount = 0
local deformedCount = 0
local wobbleAudit = nil
local wheelDiagBuf = nil
local ffbBuf = {t = 0, n = 0, ffb = {}, dL = {}, dR = {}, flS = {}, frS = {}, spdSum = 0, strSum = 0}
local bandBuf = nil
local bandCooldown = {}

local CLOSURES = {
  {
    id = "door_FL", ctrl = "door_FL_coupler", h0 = "df1l", h1 = "df7l", edge = "df6l", bref = "t3",
    watchPairs = {{"df6l", "d4l"}, {"df9l", "b4l"}, {"df14ll", "d4l"}},
    panelNodes = {"df1l","df2l","df3l","df4l","df5l","df6l","df7l","df8l","df9l","df10l","df11l"},
    minOpen = 20, maxOpen = 80,
  },
  {
    id = "door_FR", ctrl = "door_FR_coupler", h0 = "df1r", h1 = "df7r", edge = "df6r", bref = "t3",
    watchPairs = {{"df6r", "d4r"}, {"df9r", "b4r"}, {"df14rr", "d4r"}},
    panelNodes = {"df1r","df2r","df3r","df4r","df5r","df6r","df7r","df8r","df9r","df10r","df11r"},
    minOpen = 20, maxOpen = 80,
  },
  {
    id = "door_RL", ctrl = "door_RL_coupler", h0 = "dr3l", h1 = "dr9l", edge = "dr4l", bref = "t3",
    watchPairs = {{"dr4l", "d3l"}, {"dr7l", "b3l"}, {"dr14ll", "s3l"}},
    panelNodes = {"dr1l","dr2l","dr3l","dr4l","dr5l","dr6l","dr7l","dr8l","dr9l","dr10l","dr11l"},
    minOpen = 20, maxOpen = 80,
  },
  {
    id = "door_RR", ctrl = "door_RR_coupler", h0 = "dr3r", h1 = "dr9r", edge = "dr4r", bref = "t3",
    watchPairs = {{"dr4r", "d3r"}, {"dr7r", "b3r"}, {"dr14rr", "s3r"}},
    panelNodes = {"dr1r","dr2r","dr3r","dr4r","dr5r","dr6r","dr7r","dr8r","dr9r","dr10r","dr11r"},
    minOpen = 20, maxOpen = 80,
  },
  {
    id = "tailgate", ctrl = "tailgateCoupler", h0 = "tg1l", h1 = "tg1r", edge = "tg4", bref = "rc1",
    watchPairs = {{"tg4", "rb3"}, {"tg3l", "rt2l"}, {"tg3r", "rt2r"}, {"tg4l", "ru2l"}, {"tg4r", "ru2r"}},
    panelNodes = {"tg1l","tg1","tg1r","tg2l","tg2","tg2r","tg3l","tg3","tg3r","tg4l","tg4","tg4r"},
    minOpen = 55, maxOpen = 95,
  },
  {
    id = "hood", ctrl = "hoodCatchCoupler", h0 = "hd1l", h1 = "hd1r", edge = "hd3", bref = "fc1",
    watchPairs = {{"hd3", "fb3"}, {"hd2l", "fu2l"}, {"hd2r", "fu2r"}, {"hd3l", "fu1l"}, {"hd3r", "fu1r"}},
    panelNodes = {"hd1l","hd1","hd1r","hd2l","hd2","hd2r","hd3l","hd3","hd3r"},
    minOpen = 35, maxOpen = 70,
  },
}

local closureMeta = {}
local closureWatch = {}
local testRunner = nil

local function resetFfbBuf()
  ffbBuf = {t = 0, n = 0, ffb = {}, dL = {}, dR = {}, flS = {}, frS = {}, spdSum = 0, strSum = 0}
end

local function pairKey(a, b)
  return a < b and (a .. ":" .. b) or (b .. ":" .. a)
end

local function safeNodePos(name)
  local cid = nodeByName[name]
  return cid and obj:getNodePosition(cid) or nil
end

local function beamLenMm(nameA, nameB)
  local a, b = nodeByName[nameA], nodeByName[nameB]
  if not a or not b then return 0 end
  local cid = beamByPair[pairKey(a, b)]
  return cid and (obj:getBeamLength(cid) * 1000) or 0
end

local function stats1d(arr)
  local n = #arr
  if n < 2 then return 0, 0, 0 end
  local sum, lo, hi = 0, arr[1], arr[1]
  for i = 1, n do
    local v = arr[i]
    sum = sum + v
    if v < lo then lo = v end
    if v > hi then hi = v end
  end
  local mean = sum / n
  local sq, zc = 0, 0
  local prev = arr[1] - mean
  for i = 1, n do
    local d = arr[i] - mean
    sq = sq + d * d
    if i > 1 and ((prev <= 0 and d > 0) or (prev >= 0 and d < 0)) then zc = zc + 1 end
    prev = d
  end
  return hi - lo, math.sqrt(sq / n), zc
end

local function signedHingeAngleDeg(pH0, pH1, pRef, pEdge)
  local u = pH1 - pH0
  local uLen = u:length()
  if uLen < 1e-6 then return 0 end
  u = u / uLen
  local rRef = pRef - pH0
  rRef = rRef - u * rRef:dot(u)
  local rEdge = pEdge - pH0
  rEdge = rEdge - u * rEdge:dot(u)
  local l1, l2 = rRef:length(), rEdge:length()
  if l1 < 1e-6 or l2 < 1e-6 then return 0 end
  rRef, rEdge = rRef / l1, rEdge / l2
  local sinA = rRef:cross(rEdge):dot(u)
  local cosA = rRef:dot(rEdge)
  return math.deg(math.atan2(sinA, cosA))
end

local function isTruthy(v)
  return v == true or (type(v) == "number" and v > 0.5)
end

local function wrapDeg(d)
  while d > 180 do d = d - 360 end
  while d < -180 do d = d + 360 end
  return d
end

local function getCouplerState(ctrlName)
  local c = controller and controller.getController(ctrlName) or nil
  if not c then return "MISSING", nil end
  local st = (c.getGroupState and c.getGroupState()) or c.groupState or "unknown"
  return tostring(st), c
end

local function closureMetrics(def)
  local st, ctrl = getCouplerState(def.ctrl)
  local pH0, pH1 = safeNodePos(def.h0), safeNodePos(def.h1)
  local pEdge, pRef = safeNodePos(def.edge), safeNodePos(def.bref)
  local angleDeg = 0
  if pH0 and pH1 and pEdge and pRef and closureMeta[def.id] then
    local liveA = signedHingeAngleDeg(pH0, pH1, pRef, pEdge)
    angleDeg = math.abs(wrapDeg(liveA - closureMeta[def.id].ang0))
  end

  local maxDispMm = 0
  local worstPair = ""
  for _, pair in ipairs(def.watchPairs) do
    local pA, pB = safeNodePos(pair[1]), safeNodePos(pair[2])
    local sA, sB = spawnPos[pair[1]], spawnPos[pair[2]]
    if pA and pB and sA and sB then
      local dMm = math.abs((pA - pB):length() - (sA - sB):length()) * 1000
      if dMm > maxDispMm then
        maxDispMm = dMm
        worstPair = pair[1] .. "-" .. pair[2]
      end
    end
  end

  local baseVel = obj:getVelocity()
  local maxJitterMs = 0
  for _, nn in ipairs(def.panelNodes) do
    local cid = nodeByName[nn]
    if cid then
      local nv = obj:getNodeVelocityVector(cid)
      local spd = (nv - baseVel):length()
      if spd > maxJitterMs then maxJitterMs = spd end
    end
  end

  local maxStrainPct = 0
  local pSet = closureMeta[def.id] and closureMeta[def.id].panelBeams or {}
  for _, cid in ipairs(pSet) do
    local rl = refLen[cid]
    if rl and rl > 1e-4 then
      local stPct = math.abs(obj:getBeamLength(cid) / rl - 1) * 100
      if stPct > maxStrainPct then maxStrainPct = stPct end
    end
  end

  -- Measure edge vertical sag/wobble along vehicle up-axis relative to lower hinge (tracks Z-axis door wobble)
  local zDeltaMm = 0
  if pH0 and pEdge and closureMeta[def.id] then
    local up = obj:getDirectionVectorUp()
    local liveDz = (pEdge - pH0):dot(up)
    zDeltaMm = (liveDz - closureMeta[def.id].dz0) * 1000
  end

  return {
    state = st, ctrl = ctrl, angleDeg = angleDeg,
    maxDispMm = maxDispMm, worstPair = worstPair,
    jitterMs = maxJitterMs, maxStrainPct = maxStrainPct,
    zDeltaMm = zDeltaMm,
  }
end

local bench = {}

local function resetBench()
  local pos = obj:getPosition()
  local kwh = battery and (battery.storedEnergy / 3600000) or 0
  bench = {
    distM = 0,
    lastPos = vec3(pos.x, pos.y, pos.z),
    startKwh = kwh,
    maxSpeedKmh = 0,
    peakDriveKw = 0,
    peakRegenKw = 0,
    peakTorqueNm = 0,
    latGSmooth = 0,
    peakLatG = 0,
    rollAtPeakLatG = 0,
    onePedalSmooth = 0,
    prevFwdSpd = nil,
    peakOnePedalG = 0,
    opActive = false,
    opStartSpd = 0,
    opTime = 0,
    opPeakG = 0,
    opPeakKw = 0,
    opMaxBrk = 0,
    maxRearToe = 0,
    maxRearCamb = 0,
    maxFrontSteer = 0,
    accelState = "idle",
    accelTime = 0,
    t60 = nil,
    accelSlipSum = 0,
    accelSamples = 0,
    brakeActive = false,
    brakeStartPos = nil,
    brakeStartSpeed = 0,
    brakeStartHeading = nil,
    brakePeakG = 0,
    brakeTime = 0,
    brakeAbsTime = 0,
    brakeMaxYawDeg = 0,
    brakeMaxSlip = {FL = 0, FR = 0, RL = 0, RR = 0},
    brakeMaxTempF = 0,
    brakeMaxTempR = 0,
    skidActive = false,
    skidTime = 0,
    skidLatSum = 0,
    skidLatPeak = 0,
    skidRollSum = 0,
    skidSpdSum = 0,
    skidUsDegSum = 0,
    skidEscTime = 0,
    skidMaxRearToe = 0,
    skidSamples = 0,
    passState = "idle",
    passTime = 0,
    passPeakKw = 0,
    cruiseT = 0,
    cruiseSpd0 = 0,
    cruiseSpdSum = 0,
    cruiseKwSum = 0,
    cruiseLoadFSum = 0,
    cruiseLoadRSum = 0,
    cruiseN = 0,
    cruiseCooldown = 0,
    coastActive = false,
    coastStartSpd = 0,
    coastS1 = 0,
    coastSx = 0,
    coastSxx = 0,
    coastSy = 0,
    coastSxy = 0,
    coastPrevV = nil,
    coastT = 0,
    spawnMassKg = 1270,
    spawnLoadF = 6000,
    spawnLoadR = 6500,
    turnActive = false,
    turnDir = 0,
    turnYawRad = 0,
    turnArcM = 0,
    turnPrevFwd = nil,
    turnPrevOuter = nil,
    turnOuterPts = {},
    turnOutSum = 0,
    turnInSum = 0,
    turnSpdSum = 0,
    turnN = 0,
    turnCooldown = 0,
    lcActive = false,
    lcTime = 0,
    lcCalmTime = 0,
    lcStartSpd = 0,
    lcMinSpd = 999,
    lcPeakYawDegS = 0,
    lcPeakLatG = 0,
    lcPeakRoll = 0,
    lcMaxRearToe = 0,
    lcEscTime = 0,
    lcTcsTime = 0,
    lcPrevFwd = nil,
    lcLastStrSign = 0,
    lcSignChanges = 0,
    lcCooldown = 0,
  }
end

local function wheelAngles(inName, outName, isLeft)
  local pIn, pOut = safeNodePos(inName), safeNodePos(outName)
  if not pIn or not pOut then return 0, 0 end
  local fwd = obj:getDirectionVector()
  local right = obj:getDirectionVectorRight()
  local up = obj:getDirectionVectorUp()
  local ax = pOut - pIn
  local outSign = isLeft and -1 or 1
  local lat = ax:dot(right) * outSign
  local lon = ax:dot(fwd)
  local vrt = ax:dot(up)
  local steerDeg = math.deg(math.atan2(lon * (isLeft and -1 or 1), math.max(1e-6, lat)))
  local camberDeg = math.deg(math.atan2(-vrt, math.max(1e-6, lat)))
  return steerDeg, camberDeg
end

local function beamRatio(nameA, nameB)
  local a, b = nodeByName[nameA], nodeByName[nameB]
  if not a or not b then return 1 end
  local cid = beamByPair[pairKey(a, b)]
  if not cid or not refLen[cid] or refLen[cid] <= 1e-6 then return 1 end
  return obj:getBeamLength(cid) / refLen[cid]
end

local function beamStressN(cid)
  if not cid or not obj.getBeamStress then return 0 end
  return obj:getBeamStress(cid) or 0
end

local function logFrontAudit(tag)
  if not initialized or not v or not v.data or not v.data.beams then return end
  tag = tag or "FRONT_AUDIT"

  -- 1) Top stressed beams involving front suspension / steering / swaybar / front wheels
  local isFrontSusp = function(n)
    return n:match("^fw1") or n:match("^fk[busc]") or n:match("^fs[bt]") or n:match("^frk") or n:match("^fm[lu]") or n:match("^arb[f]")
  end
  local fBeams = {}
  local supportActive = {}
  for cid, b in pairs(v.data.beams) do
    if type(b) == "table" and b.id1 and b.id2 then
      local n1 = v.data.nodes[b.id1] and v.data.nodes[b.id1].name or ""
      local n2 = v.data.nodes[b.id2] and v.data.nodes[b.id2].name or ""
      if isFrontSusp(n1) or isFrontSusp(n2) then
        local st = beamStressN(cid)
        local rl = refLen[cid] or obj:getBeamRefLength(cid) or 0
        local cl = obj:getBeamLength(cid) or rl
        local dMm = (cl - rl) * 1000
        local bType = b.beamType or "|NORMAL"
        table.insert(fBeams, {n1 = n1, n2 = n2, st = st, absSt = math.abs(st), dMm = dMm, rl = rl, bType = bType, k = b.beamSpring or 0, pc = b.beamPrecompression or 1})
        if bType == "|SUPPORT" and rl > 1e-4 and (cl / rl) < ((b.beamPrecompression or 1) + 0.02) then
          table.insert(supportActive, string.format("%s-%s(r=%.3f<pc=%.2f,F=%.0fN)", n1, n2, cl / rl, b.beamPrecompression or 1, st))
        end
      end
    end
  end
  table.sort(fBeams, function(a, b) return a.absSt > b.absSt end)
  local topLines = {}
  for i = 1, math.min(14, #fBeams) do
    local x = fBeams[i]
    table.insert(topLines, string.format("%s-%s[%.0fN,dL=%+.2fmm,%s]", x.n1, x.n2, x.st, x.dMm, x.bType))
  end
  log("I", "bmwi3_debug", string.format("%s_TOP_BEAMS %s", tag, table.concat(topLines, " | ")))
  if #supportActive > 0 then
    log("W", "bmwi3_debug", string.format("%s_SUPPORT_ACTIVE %s", tag, table.concat(supportActive, " ")))
  else
    log("I", "bmwi3_debug", string.format("%s_SUPPORT_ACTIVE none", tag))
  end

  -- 2) Front knuckle/hub/rack node displacements from spawn & velocities
  local watchNodes = {"fw1l","fw1ll","fkbl","fkul","fksl","fkcl","fsbl","frkl","fw1r","fw1rr","fkbr","fkur","fksr","fkcr","fsbr","frkr"}
  local baseVel = obj:getVelocity()
  local refCid = nodeByName["t3"] or nodeByName["f3"]
  local pRef = refCid and obj:getNodePosition(refCid) or vec3(0,0,0)
  local sRef = (refCid and spawnPos["t3"]) or spawnPos["f3"] or vec3(0,0,0)
  local nodeParts = {}
  for _, nn in ipairs(watchNodes) do
    local cid = nodeByName[nn]
    if cid and spawnPos[nn] then
      local curRel = obj:getNodePosition(cid) - pRef
      local spRel = spawnPos[nn] - sRef
      local d = (curRel - spRel) * 1000
      local vRel = (obj:getNodeVelocityVector(cid) - baseVel):length()
      table.insert(nodeParts, string.format("%s(d=%.1f,%.1f,%.1fmm v=%.3f)", nn, d.x, d.y, d.z, vRel))
    end
  end
  log("I", "bmwi3_debug", string.format("%s_NODES %s", tag, table.concat(nodeParts, " ")))

  -- 3) Hydro beams & FFB state
  local hL = (nodeByName["fksl"] and nodeByName["frkl"]) and beamByPair[pairKey(nodeByName["fksl"], nodeByName["frkl"])] or nil
  local hR = (nodeByName["fksr"] and nodeByName["frkr"]) and beamByPair[pairKey(nodeByName["fksr"], nodeByName["frkr"])] or nil
  local fL, fR = beamStressN(hL), beamStressN(hR)
  local ffbVal = hydros and hydros.forceAtWheel or 0
  local ffbNorm = hydros and hydros.forceAtWheelNorm or 0
  local ffbCoef = hydros and hydros.FFBcoef or (v.data.input and v.data.input.FFBcoef or 0)
  local psMult = hydros and hydros.wheelPowerSteeringCoef or -1
  log("I", "bmwi3_debug", string.format(
    "%s_HYDRO stress(L=%.0fN R=%.0fN diff=%.0fN) len(L=%.2fmm R=%.2fmm) | ffb=%.3f norm=%.1f%% coef=%s psCoef=%.3f",
    tag, fL, fR, fL - fR, beamLenMm("fksl", "frkl"), beamLenMm("fksr", "frkr"),
    ffbVal, ffbNorm * 100, tostring(ffbCoef), tonumber(psMult) or -1))

  -- 4) Wheel states (pressure, load, radius, slip, torque)
  if wheels and wheels.wheels then
    local wParts = {}
    for _, w in pairs(wheels.wheels) do
      if w.name then
        table.insert(wParts, string.format(
          "%s(F=%.0fN r=%.4fm psi=%.1f av=%.1f trq=%.0f brk=%.0f)",
          w.name, math.abs(w.downForce or 0), w.radius or 0, (w.pressure or 0) / 6894.76,
          w.angularVelocity or 0, w.torque or 0, w.brakingTorque or 0))
      end
    end
    table.sort(wParts)
    log("I", "bmwi3_debug", string.format("%s_WHEELS %s", tag, table.concat(wParts, " | ")))
  end
end

local function bandForSpeed(spdKmh, strIn)
  if spdKmh < 0.8 and math.abs(strIn) < 0.05 then return "0_STILL"
  elseif spdKmh >= 4 and spdKmh <= 12 and math.abs(strIn) < 0.08 then return "1_LOW_8"
  elseif spdKmh >= 35 and spdKmh <= 60 and math.abs(strIn) < 0.08 then return "2_MID_50"
  elseif spdKmh >= 85 and spdKmh <= 120 and math.abs(strIn) < 0.08 then return "3_HI_100"
  elseif spdKmh >= 125 and math.abs(strIn) < 0.08 then return "4_TOP_140"
  end
  return nil
end

local function stepBandDiag(dt, spdKmh, strIn, flSteer, frSteer, flCamb, frCamb, crashActive)
  for k, cd in pairs(bandCooldown) do
    if cd > 0 then bandCooldown[k] = cd - dt end
  end
  local bname = bandForSpeed(spdKmh, strIn)
  if not bname or crashActive then
    bandBuf = nil
    return
  end
  if (bandCooldown[bname] or 0) > 0 then return end
  if not bandBuf or bandBuf.name ~= bname then
    bandBuf = {
      name = bname, t = 0, n = 0, spdSum = 0,
      ffb = {}, str = {}, fL = {}, fR = {}, fDiff = {},
      flS = {}, frS = {}, flZ = {}, frZ = {}, loadFL = {}, loadFR = {},
    }
  end
  local b = bandBuf
  local n = b.n + 1
  b.n = n
  b.t = b.t + dt
  b.spdSum = b.spdSum + spdKmh
  b.ffb[n] = (hydros and hydros.forceAtWheelNorm or 0) * 100
  b.str[n] = strIn
  local hL = (nodeByName["fksl"] and nodeByName["frkl"]) and beamByPair[pairKey(nodeByName["fksl"], nodeByName["frkl"])] or nil
  local hR = (nodeByName["fksr"] and nodeByName["frkr"]) and beamByPair[pairKey(nodeByName["fksr"], nodeByName["frkr"])] or nil
  local sL, sR = beamStressN(hL), beamStressN(hR)
  b.fL[n] = sL
  b.fR[n] = sR
  b.fDiff[n] = sL - sR
  b.flS[n] = flSteer
  b.frS[n] = frSteer
  local pRef = safeNodePos("t3") or vec3(0,0,0)
  local pFL = safeNodePos("fw1l")
  local pFR = safeNodePos("fw1r")
  local up = obj:getDirectionVectorUp()
  b.flZ[n] = pFL and ((pFL - pRef):dot(up) * 1000) or 0
  b.frZ[n] = pFR and ((pFR - pRef):dot(up) * 1000) or 0
  local lFL, lFR = 0, 0
  if wheels and wheels.wheels then
    for _, w in pairs(wheels.wheels) do
      if w.name == "FL" then lFL = math.abs(w.downForce or 0)
      elseif w.name == "FR" then lFR = math.abs(w.downForce or 0) end
    end
  end
  b.loadFL[n] = lFL
  b.loadFR[n] = lFR

  if b.t >= 1.0 and n >= 20 then
    local avgSpd = b.spdSum / n
    local ffbP2P, ffbRms, ffbZc = stats1d(b.ffb)
    local ffbMean = 0; for i = 1, n do ffbMean = ffbMean + b.ffb[i] end; ffbMean = ffbMean / n
    local strP2P, _, strZc = stats1d(b.str)
    local dP2P, dRms, dZc = stats1d(b.fDiff)
    local lP2P = select(1, stats1d(b.fL))
    local rP2P = select(1, stats1d(b.fR))
    local flSP2P, _, flSZc = stats1d(b.flS)
    local frSP2P = select(1, stats1d(b.frS))
    local flZP2P, _, flZZc = stats1d(b.flZ)
    local frZP2P = select(1, stats1d(b.frZ))
    local ldFLP2P = select(1, stats1d(b.loadFL))
    local ldFRP2P = select(1, stats1d(b.loadFR))
    local ffbHz = ffbZc / (2 * b.t)
    local strHz = strZc / (2 * b.t)
    local dHz = dZc / (2 * b.t)
    local zHz = flZZc / (2 * b.t)
    local revHz = (avgSpd / 3.6) / (2 * math.pi * 0.3498)
    log("I", "bmwi3_debug", string.format(
      "FFB_BAND %-9s spd=%.1fkm/h (1xRev=%.1fHz) | ffb(mean=%+.1f%% p2p=%.1f%% rms=%.1f%% %.1fHz) | strIn(p2p=%.3f %.1fHz) | hydroN(diffP2P=%.0fN %.1fHz L=%.0f R=%.0f) | steerP2P=(L:%.2f R:%.2fdeg) | hopZ=(L:%.1f R:%.1fmm %.1fHz) | loadP2P=(L:%.0f R:%.0fN)",
      b.name, avgSpd, revHz, ffbMean, ffbP2P, ffbRms, ffbHz, strP2P, strHz, dP2P, dHz, lP2P, rP2P, flSP2P, frSP2P, flZP2P, frZP2P, zHz, ldFLP2P, ldFRP2P))
    bandCooldown[b.name] = 12.0
    bandBuf = nil
  end
end

local function logFullCheck(tag)
  if not initialized then return end
  tag = tag or "CHECK"
  local stats = obj.calcBeamStats and obj:calcBeamStats() or {}
  local totalKg = stats.total_weight or 0
  local wheelKg = stats.wheel_weight or 0
  local chassisKg = stats.chassis_weight or (totalKg - wheelKg)

  local wLoads = {}
  if wheels and wheels.wheels then
    for _, w in pairs(wheels.wheels) do
      if w.name then
        wLoads[w.name] = math.abs(w.downForce or 0)
      end
    end
  end
  local flSteer, flCamb = wheelAngles("fw1l", "fw1ll", true)
  local frSteer, frCamb = wheelAngles("fw1r", "fw1rr", false)
  local rlToe, rlCamb = wheelAngles("rw1l", "rw1ll", true)
  local rrToe, rrCamb = wheelAngles("rw1r", "rw1rr", false)

  if tag == "SPAWN" and totalKg > 500 then
    bench.spawnMassKg = totalKg
    bench.spawnLoadF = (wLoads.FL or 0) + (wLoads.FR or 0)
    bench.spawnLoadR = (wLoads.RL or 0) + (wLoads.RR or 0)
  end
  log("I", "bmwi3_debug", string.format(
    "%s_MASS total=%.1fkg (chassis=%.1f wheels=%.1f) | loads(N) FL=%.0f FR=%.0f RL=%.0f RR=%.0f | align FL(s=%.1f c=%.1f) FR(s=%.1f c=%.1f) RL(t=%.2f c=%.1f) RR(t=%.2f c=%.1f)",
    tag, totalKg, chassisKg, wheelKg,
    wLoads.FL or 0, wLoads.FR or 0, wLoads.RL or 0, wLoads.RR or 0,
    flSteer, flCamb, frSteer, frCamb, rlToe, rlCamb, rrToe, rrCamb))

  local ctrlNames = {"vehicleController", "door_FL_coupler", "door_FR_coupler", "door_RL_coupler", "door_RR_coupler", "tailgateCoupler", "hoodCatchCoupler"}
  local missing = {}
  for _, cn in ipairs(ctrlNames) do
    if not (controller and controller.getController(cn)) then table.insert(missing, cn) end
  end
  local absCnt = 0
  if wheels and wheels.wheels then
    for _, w in pairs(wheels.wheels) do
      if w.hasABS or w.enableABS then
        absCnt = absCnt + 1
      end
    end
  end
  local ptOk = (motor ~= nil and battery ~= nil)
  local psCtrl = controller and controller.getController("powerSteering") or nil
  local psInfo = psCtrl and (psCtrl.setParameters and "OK(setParam)" or "OK(static)") or "MISSING"
  log(#missing == 0 and ptOk and "I" or "W", "bmwi3_debug", string.format(
    "%s_CTRL motor=%s battery=%s abs=%d/4 ps=%s missingControllers=%s | beams broken=%d deformed=%d",
    tag, motor and "OK" or "MISSING", battery and "OK" or "MISSING",
    absCnt, psInfo,
    #missing == 0 and "none" or table.concat(missing, ","), brokenCount, deformedCount))

  local issues = 0
  for _, def in ipairs(CLOSURES) do
    local m = closureMetrics(def)
    local closedWarn = (m.state == "attached" and (m.maxDispMm > 12.0 or m.angleDeg > 2.5 or m.maxStrainPct > 1.5))
    local jitterWarn = m.jitterMs > 0.15
    local ok = (m.state ~= "MISSING") and (not closedWarn) and (not jitterWarn)
    if not ok then issues = issues + 1 end
    log(ok and "I" or "W", "bmwi3_debug", string.format(
      "%s_CLOSURE %-8s %s | state=%-9s ang=%5.1fdeg disp=%5.1fmm(%s) jitter=%.3fm/s strain=%.2f%%",
      tag, def.id, ok and "OK  " or "WARN", m.state, m.angleDeg, m.maxDispMm, m.worstPair, m.jitterMs, m.maxStrainPct))
  end
  log(issues == 0 and brokenCount == 0 and "I" or "W", "bmwi3_debug", string.format(
    "%s_VERDICT %s (closureIssues=%d broken=%d deformed=%d)",
    tag, (issues == 0 and brokenCount == 0) and "PASS" or "WARN", issues, brokenCount, deformedCount))
  logFrontAudit(tag)
end

local function logSummary(tag)
  if not initialized then return end
  local curKwh = battery and (battery.storedEnergy / 3600000) or 0
  local capKwh = battery and (battery.capacity or 37.9) or 37.9
  local usedKwh = math.max(0, bench.startKwh - curKwh)
  local distKm = bench.distM / 1000
  local kwhPer100 = distKm > 0.05 and (usedKwh / distKm * 100) or 0
  local estRange = kwhPer100 > 0.1 and (capKwh / kwhPer100 * 100) or 0

  log("I", "bmwi3_debug", string.format(
    "%s dist=%.2fkm | maxSpd=%.1f(150) | pwr=%.1fkW(125) trq=%.0fNm(250) regen=%.1fkW(50) 1ped=%.2fg | latG=%.2fg@roll=%.1fdeg(0.77-0.80g) | maxRearToe=%.2f maxRearCamb=%.2f maxFSteer=%.1f | cons=%.1fkWh/100km(13-16) range=%.0fkm(285-310) soc=%.1f%%",
    tag or "SUMMARY", distKm, bench.maxSpeedKmh,
    bench.peakDriveKw, bench.peakTorqueNm, bench.peakRegenKw, bench.peakOnePedalG,
    bench.peakLatG, bench.rollAtPeakLatG,
    bench.maxRearToe, bench.maxRearCamb, bench.maxFrontSteer,
    kwhPer100, estRange, capKwh > 0 and (curKwh / capKwh * 100) or 0))
end

local function startClosureTest(filterId)
  local queue = {}
  for _, def in ipairs(CLOSURES) do
    if not filterId or def.id == filterId then table.insert(queue, def) end
  end
  if #queue == 0 then
    log("W", "bmwi3_debug", "testClosure: unknown id '" .. tostring(filterId) .. "' (valid: door_FL, door_FR, door_RL, door_RR, tailgate, hood)")
    return
  end
  testRunner = {
    queue = queue, idx = 1, phase = "start", timer = 0,
    passed = 0, total = #queue,
    restDispMm = 0, peakDeg = 0, lateAngles = {}, maxOtherJitter = 0, closeTime = nil,
  }
  log("I", "bmwi3_debug", string.format("TEST_CLOSURES_START count=%d (keep vehicle stationary)", #queue))
end

local function stepTestRunner(dt)
  if not testRunner then return end
  local tr = testRunner
  local def = tr.queue[tr.idx]
  if not def then
    log(tr.passed == tr.total and "I" or "W", "bmwi3_debug",
      string.format("TEST_CLOSURES_DONE passed=%d/%d broken=%d", tr.passed, tr.total, brokenCount))
    testRunner = nil
    return
  end

  local m = closureMetrics(def)
  tr.timer = tr.timer + dt

  if tr.phase == "start" then
    if not m.ctrl then
      log("E", "bmwi3_debug", string.format("TEST_CLOSURE %-8s FAIL (missing controller %s)", def.id, def.ctrl))
      tr.idx = tr.idx + 1
      tr.timer = 0
      return
    end
    tr.restDispMm = m.maxDispMm
    tr.peakDeg = m.angleDeg
    tr.lateAngles = {}
    tr.maxOtherJitter = 0
    tr.closeTime = nil
    m.ctrl.toggleGroup()
    tr.phase = "opening"
    tr.timer = 0
  elseif tr.phase == "opening" then
    if m.angleDeg > tr.peakDeg then tr.peakDeg = m.angleDeg end
    if tr.timer >= 1.8 then table.insert(tr.lateAngles, m.angleDeg) end
    for _, odef in ipairs(CLOSURES) do
      if odef.id ~= def.id then
        local om = closureMetrics(odef)
        if om.jitterMs > tr.maxOtherJitter then tr.maxOtherJitter = om.jitterMs end
      end
    end
    if tr.timer >= 2.6 then
      tr.settledDeg = m.angleDeg
      tr.openPtp = select(1, stats1d(tr.lateAngles))
      m.ctrl.toggleGroup()
      tr.phase = "closing"
      tr.timer = 0
    end
  elseif tr.phase == "closing" then
    if m.state == "attached" and not tr.closeTime then
      tr.closeTime = tr.timer
    end
    if (tr.closeTime and tr.timer >= tr.closeTime + 0.5) or tr.timer >= 2.8 then
      local latched = (m.state == "attached")
      local openOk = (tr.settledDeg >= def.minOpen and tr.peakDeg <= def.maxOpen and tr.openPtp < 5.0)
      local restOk = (tr.restDispMm < 12.0 and m.maxDispMm < 12.0)
      local ok = latched and openOk and restOk
      if ok then tr.passed = tr.passed + 1 end
      log(ok and "I" or "W", "bmwi3_debug", string.format(
        "TEST_CLOSURE %-8s %s | rest=%.1fmm open(peak=%.1fdeg set=%.1fdeg ptp=%.1fdeg) close=%s(%.2fs endDisp=%.1fmm) otherJitter=%.2fm/s",
        def.id, ok and "PASS" or "FAIL",
        tr.restDispMm, tr.peakDeg, tr.settledDeg, tr.openPtp,
        latched and "LATCHED" or m.state, tr.closeTime or tr.timer, m.maxDispMm, tr.maxOtherJitter))
      tr.idx = tr.idx + 1
      tr.phase = "start"
      tr.timer = 0
    end
  end
end

local function stepClosureWatcher(dt)
  if testRunner then return end
  for _, def in ipairs(CLOSURES) do
    local w = closureWatch[def.id]
    local m = closureMetrics(def)
    if w then
      if m.state ~= w.lastState then
        log("I", "bmwi3_debug", string.format(
          "CLOSURE_EVENT %-8s %s -> %s | ang=%.1fdeg disp=%.1fmm(%s) jitter=%.2fm/s",
          def.id, w.lastState, m.state, m.angleDeg, m.maxDispMm, m.worstPair, m.jitterMs))
        if w.lastState == "attached" and m.state ~= "attached" then
          w.peakDeg = m.angleDeg
          w.zSamples = {m.zDeltaMm}
          w.settleTimer = 0
        elseif m.state == "attached" then
          w.settleTimer = nil
        end
        w.lastState = m.state
      elseif w.settleTimer then
        w.settleTimer = w.settleTimer + dt
        if m.angleDeg > w.peakDeg then w.peakDeg = m.angleDeg end
        if w.zSamples then table.insert(w.zSamples, m.zDeltaMm) end
        if w.settleTimer >= 2.5 then
          if def.id:sub(1, 5) == "door_" then
            local zPtp = w.zSamples and select(1, stats1d(w.zSamples)) or 0
            log("I", "bmwi3_debug", string.format(
              "CLOSURE_OPEN  %-8s peak=%.1fdeg settled=%.1fdeg zSag=%.1fmm zWobble=%.1fmm strain=%.2f%% jitter=%.2fm/s",
              def.id, w.peakDeg, m.angleDeg, m.zDeltaMm, zPtp, m.maxStrainPct, m.jitterMs))
          else
            log("I", "bmwi3_debug", string.format(
              "CLOSURE_OPEN  %-8s peak=%.1fdeg settled=%.1fdeg strain=%.2f%% jitter=%.2fm/s",
              def.id, w.peakDeg, m.angleDeg, m.maxStrainPct, m.jitterMs))
          end
          w.settleTimer = nil
        end
      end
    end
  end
end

local beamMeta, zoneStats, bgTotal, bgBroken, bgFirstMs, dgTriggered = {}, {}, {}, {}, {}, {}
local crashRec = {
  active = false, done = false, t = 0, preSpd = 0, preBuf = {},
  impactSpd = 0, peakG = 0, peakLongG = 0, peakLatG = 0,
  peakGx = 0, peakGy = 0, minSpd = 999, reboundSpd = 0, tStopMs = 0,
  lastEvents = 0, simTime = 0,
}

local function classifyZone(n1, n2)
  local function tag(n)
    if n:match("^bf") then return "bumper_F"
    elseif n:match("^fn.*l$") then return "fender_FL"
    elseif n:match("^fn.*r$") then return "fender_FR"
    elseif n:match("^mi.*l$") then return "mirror_L"
    elseif n:match("^mi.*r$") then return "mirror_R"
    elseif n:match("^df.*l$") then return "door_FL"
    elseif n:match("^df.*r$") then return "door_FR"
    elseif n:match("^dr.*l$") then return "door_RL"
    elseif n:match("^dr.*r$") then return "door_RR"
    elseif n:match("^hd") then return "hood"
    elseif n:match("^tg") then return "tailgate"
    elseif n:match("^f[cbxut]") then return "front_crush"
    elseif n:match("^r[cbxuts]") then return "rear_crush"
    elseif n:match("^[fr][wkhm]") then return "suspension"
    elseif n:match("^[ftsdb][1-5]") or n:match("^r[1-7]") or n:match("^c0") or n:match("^dw1") or n:match("^bh1") then return "cabin_cell"
    else return "other" end
  end
  local z1, z2 = tag(n1), tag(n2)
  if z1 ~= "cabin_cell" and z1 ~= "other" then return z1 end
  if z2 ~= "cabin_cell" and z2 ~= "other" then return z2 end
  return z1
end

local function spanShortPct(nA, nB)
  local ca, cb = nodeByName[nA], nodeByName[nB]
  if not ca or not cb or not spawnPos[nA] or not spawnPos[nB] then return 0, 0 end
  local l0 = (spawnPos[nA] - spawnPos[nB]):length()
  if l0 < 1e-4 then return 0, 0 end
  local lc = (obj:getNodePosition(ca) - obj:getNodePosition(cb)):length()
  local dMm = (l0 - lc) * 1000
  return (1 - lc / l0) * 100, dMm
end

local function logCrashReport(prefix)
  prefix = prefix or "CRASH"
  if crashRec.active or crashRec.done then
    local dir
    if math.abs(crashRec.peakGy) >= math.abs(crashRec.peakGx) * 1.4 then
      dir = crashRec.peakGy > 0 and "FRONT" or "REAR"
    elseif math.abs(crashRec.peakGx) >= math.abs(crashRec.peakGy) * 1.4 then
      dir = crashRec.peakGx > 0 and "RIGHT" or "LEFT"
    else
      dir = (crashRec.peakGy >= 0 and "FRONT-" or "REAR-") .. (crashRec.peakGx >= 0 and "RIGHT" or "LEFT")
    end
    log("I", "bmwi3_debug", string.format(
      "%s_IMPACT  dir=%s spd=%.1fkm/h stop=%.0fms rebound=%.1fkm/h | peakG=%.1fg (long=%.1fg lat=%.1fg) | total broken=%d deformed=%d",
      prefix, dir, crashRec.impactSpd, crashRec.tStopMs, crashRec.reboundSpd,
      crashRec.peakG, crashRec.peakLongG, crashRec.peakLatG, brokenCount, deformedCount))
  else
    log("I", "bmwi3_debug", string.format("%s_IMPACT  snapshot | total broken=%d deformed=%d", prefix, brokenCount, deformedCount))
  end

  local flP, flMm = spanShortPct("f1l", "f5l")
  local frP, frMm = spanShortPct("f1r", "f5r")
  local rlP, rlMm = spanShortPct("r2l", "r5l")
  local rrP, rrMm = spanShortPct("r2r", "r5r")
  local wP, wMm = spanShortPct("s3l", "s3r")
  local _, fCrushL = spanShortPct("fc1l", "f1l")
  local _, fCrushR = spanShortPct("fc1r", "f1r")
  local _, rCrushL = spanShortPct("rc1l", "f5l")
  local _, rCrushR = spanShortPct("rc1r", "f5r")
  log("I", "bmwi3_debug", string.format(
    "%s_CELL    floorShort=L:%.1f%%(%.0fmm)/R:%.1f%%(%.0fmm) roofShort=L:%.1f%%(%.0fmm)/R:%.1f%%(%.0fmm) width=%.1f%%(%.0fmm) | frontCrush=L:%.0f/R:%.0fmm rearCrush=L:%.0f/R:%.0fmm",
    prefix, flP, flMm, frP, frMm, rlP, rlMm, rrP, rrMm, wP, wMm, fCrushL, fCrushR, rCrushL, rCrushR))

  local zOrder = {"bumper_F", "fender_FL", "fender_FR", "mirror_L", "mirror_R", "front_crush", "rear_crush", "cabin_cell", "hood", "tailgate", "door_FL", "door_FR", "door_RL", "door_RR", "suspension"}
  local zParts = {}
  for _, zn in ipairs(zOrder) do
    local s = zoneStats[zn]
    if s and (s.deformed > 0 or s.broken > 0) then
      table.insert(zParts, string.format("%s(d=%d/b=%d)", zn, s.deformed, s.broken))
    end
  end
  log("I", "bmwi3_debug", string.format("%s_ZONES   %s", prefix, #zParts > 0 and table.concat(zParts, " ") or "none"))

  local bgList = {}
  for bg, cnt in pairs(bgBroken) do
    if cnt > 0 then
      local tot = bgTotal[bg] or cnt
      local tag = cnt >= tot and "DETACHED" or string.format("%d/%d", cnt, tot)
      table.insert(bgList, string.format("%s(%s,%.0fms)", bg, tag, bgFirstMs[bg] or 0))
    end
  end
  table.sort(bgList)
  log("I", "bmwi3_debug", string.format("%s_DETACH  %s", prefix, #bgList > 0 and table.concat(bgList, " ") or "none"))

  -- Combine native BeamNG beamstate.deformGroupDamage with our local trigger timestamps
  local dgMap = {}
  if beamstate and beamstate.deformGroupDamage then
    for dg, info in pairs(beamstate.deformGroupDamage) do
      if type(info) == "table" and (info.damage or 0) > 0 then
        dgMap[dg] = dgTriggered[dg] or -1
      end
    end
  end
  for dg, ms in pairs(dgTriggered) do dgMap[dg] = ms end
  local dgList = {}
  for dg, ms in pairs(dgMap) do
    if ms >= 0 then
      table.insert(dgList, string.format("%s(%.0fms)", dg, ms))
    else
      table.insert(dgList, dg)
    end
  end
  table.sort(dgList)
  log("I", "bmwi3_debug", string.format("%s_GLASS   %s", prefix, #dgList > 0 and table.concat(dgList, " ") or "none"))

  local cParts = {}
  for _, def in ipairs(CLOSURES) do
    local m = closureMetrics(def)
    table.insert(cParts, string.format("%s=%s(%.1fdeg,st=%.1f%%)", def.id, m.state, m.angleDeg, m.maxStrainPct))
  end
  log("I", "bmwi3_debug", string.format("%s_CLOSURE %s", prefix, table.concat(cParts, " ")))
end

local function classifyNodePart(n)
  if n:match("^bf") then return "bumper_F"
  elseif n:match("^fn%d+l$") then return "fender_FL"
  elseif n:match("^fn%d+r$") then return "fender_FR"
  elseif n:match("^mi%d+l$") then return "mirror_L"
  elseif n:match("^mi%d+r$") then return "mirror_R"
  elseif n:match("^hd") then return "hood"
  elseif n:match("^tg") then return "tailgate"
  elseif n:match("^df%d+l") then return "door_FL"
  elseif n:match("^df%d+r") then return "door_FR"
  elseif n:match("^dr%d+l") then return "door_RL"
  elseif n:match("^dr%d+r") then return "door_RR"
  elseif n:match("^dsh") or n == "int_strw" then return "dash_steer"
  elseif n:match("^sf") then return "seats_F"
  elseif n:match("^f[cbuxtp]") or n:match("^fe") or n:match("^h[12]") then return "front_crush"
  elseif n:match("^r[cbxuts]") then return "rear_crush"
  elseif n:match("^[fr][wkhm]") then return "suspension"
  elseif n:match("^[ftsdb][1-7]") or n:match("^r[1-7]") or n:match("^c0") or n:match("^dw1") or n:match("^bh1") or n:match("^dp1") or n:match("^q1") then return "cabin_cell"
  else return nil end
end

local function startWobbleAudit(tag, duration)
  wobbleAudit = { tag = tag or "WOBBLE", t = 0, dur = duration or 1.0, nodes = {} }
end

local function stepWobbleAudit(dt)
  if not wobbleAudit then return end
  wobbleAudit.t = wobbleAudit.t + dt
  local refCid = nodeByName["t3"] or nodeByName["f3"]
  local fwdCid = nodeByName["t1"] or nodeByName["f1"]
  local leftCid = nodeByName["s3l"] or nodeByName["f3l"]
  if not refCid or not fwdCid or not leftCid then wobbleAudit = nil; return end
  local pRef = obj:getNodePosition(refCid)
  local vRef = obj:getNodeVelocityVector(refCid)
  local axY = (obj:getNodePosition(fwdCid) - pRef):normalized()
  local axX = (obj:getNodePosition(leftCid) - pRef)
  axX = (axX - axY * axX:dot(axY)):normalized()
  local axZ = axX:cross(axY):normalized()

  for name, cid in pairs(nodeByName) do
    local part = classifyNodePart(name)
    if part then
      local p = obj:getNodePosition(cid) - pRef
      local lx, ly, lz = p:dot(axX), p:dot(axY), p:dot(axZ)
      local vr = obj:getNodeVelocityVector(cid) - vRef
      local spd = vr:length()
      local vz = vr:dot(axZ) + vr:dot(axX) + vr:dot(axY)
      local st = wobbleAudit.nodes[name]
      if not st then
        wobbleAudit.nodes[name] = {
          part = part, n = 1, sq = spd * spd, peak = spd,
          minX = lx, maxX = lx, minY = ly, maxY = ly, minZ = lz, maxZ = lz,
          lastSign = vz >= 0 and 1 or -1, zc = 0,
        }
      else
        st.n = st.n + 1
        st.sq = st.sq + spd * spd
        if spd > st.peak then st.peak = spd end
        if lx < st.minX then st.minX = lx elseif lx > st.maxX then st.maxX = lx end
        if ly < st.minY then st.minY = ly elseif ly > st.maxY then st.maxY = ly end
        if lz < st.minZ then st.minZ = lz elseif lz > st.maxZ then st.maxZ = lz end
        local sg = vz >= 0 and 1 or -1
        if sg ~= st.lastSign and math.abs(vz) > 0.03 then st.zc = st.zc + 1; st.lastSign = sg end
      end
    end
  end

  if wobbleAudit.t >= wobbleAudit.dur then
    local byPart = {}
    for name, st in pairs(wobbleAudit.nodes) do
      local rms = math.sqrt(st.sq / math.max(1, st.n))
      local dx, dy, dz = st.maxX - st.minX, st.maxY - st.minY, st.maxZ - st.minZ
      local p2pMm = math.sqrt(dx * dx + dy * dy + dz * dz) * 1000
      local hz = st.zc / (2 * wobbleAudit.t)
      local cur = byPart[st.part]
      if not cur or rms > cur.rms then
        byPart[st.part] = { part = st.part, node = name, rms = rms, peak = st.peak, p2pMm = p2pMm, hz = hz }
      end
    end
    local rows = {}
    for _, r in pairs(byPart) do table.insert(rows, r) end
    table.sort(rows, function(a, b) return a.rms > b.rms end)
    local jelly, top = {}, {}
    for i, r in ipairs(rows) do
      local s = string.format("%s[%s:rms=%.2fm/s,p2p=%.1fmm,%.1fHz]", r.part, r.node, r.rms, r.p2pMm, r.hz)
      if r.rms >= 0.08 or r.p2pMm >= 4.0 then table.insert(jelly, s) end
      if i <= 6 then table.insert(top, s) end
    end
    local tag = wobbleAudit.tag
    if #jelly > 0 then
      log("W", "bmwi3_debug", string.format("%s_JELLY  (%d parts) %s", tag, #jelly, table.concat(jelly, " ")))
    else
      log("I", "bmwi3_debug", string.format("%s_OK     all parts calm | top: %s", tag, table.concat(top, " ")))
    end
    wobbleAudit = nil
  end
end

local function inspectGlassMaterials()
  if not obj or not obj.queueGameEngineLua then return end
  obj:queueGameEngineLua([[
    local names = {"bmwi3_glass_ws","bmwi3_windscreen_dmg","bmwi3_glass_dmg","bmwi3_lamp_dmg"}
    for _, nm in ipairs(names) do
      local m = scenetree.findObject(nm)
      if m then
        log("I", "bmwi3_debug", string.format(
          "MAT_CHECK %-22s tr=%s blend=%s ds=%s invN=%s opF=%s opM=%s bcM=%s",
          nm, tostring(m:getField("translucent",0)), tostring(m:getField("translucentBlendOp",0)),
          tostring(m:getField("doubleSided",0)), tostring(m:getField("invertBackFaceNormals",0)),
          tostring(m:getField("opacityFactor",0)), tostring(m:getField("opacityMap",0)),
          tostring(m:getField("baseColorMap",0))))
      else
        log("W", "bmwi3_debug", "MAT_CHECK " .. nm .. " NOT FOUND in scenetree")
      end
    end
  ]])
end

local function stepCrashRecorder(dt, spdKmh)
  crashRec.simTime = crashRec.simTime + dt
  -- Keep a ~0.35s rolling buffer of recent speeds so impact speed is accurate even if decel began 1-2 frames early
  table.insert(crashRec.preBuf, spdKmh)
  if #crashRec.preBuf > 18 then table.remove(crashRec.preBuf, 1) end
  local gxG = (sensors and sensors.gx or 0) / 9.81
  local gyG = (sensors and sensors.gy or 0) / 9.81
  local horizG = math.sqrt(gxG * gxG + gyG * gyG)
  local evNow = brokenCount + deformedCount
  local evDelta = evNow - crashRec.lastEvents
  crashRec.lastEvents = evNow

  if not crashRec.active then
    if (crashRec.cooldown or 0) > 0 then
      crashRec.cooldown = crashRec.cooldown - dt
      return
    end
    local triggered = horizG >= 9.0 or (horizG >= 5.0 and (spdKmh >= 18.0 or evDelta >= 5)) or (evDelta >= 5 and spawnAuditDone)
    if triggered then
      local preMax = spdKmh
      for _, sp in ipairs(crashRec.preBuf) do if sp > preMax then preMax = sp end end
      crashRec.active = true
      crashRec.done = false
      crashRec.t = 0
      beamEventCount = 0
      crashRec.impactSpd = preMax
      crashRec.peakG = horizG
      crashRec.peakLongG = math.abs(gyG)
      crashRec.peakLatG = math.abs(gxG)
      crashRec.peakGx = gxG
      crashRec.peakGy = gyG
      crashRec.minSpd = spdKmh
      crashRec.reboundSpd = 0
      crashRec.tStopMs = 0
    end
  else
    crashRec.t = crashRec.t + dt
    if horizG > crashRec.peakG then
      crashRec.peakG = horizG
      crashRec.peakGx = gxG
      crashRec.peakGy = gyG
    end
    if math.abs(gyG) > crashRec.peakLongG then crashRec.peakLongG = math.abs(gyG) end
    if math.abs(gxG) > crashRec.peakLatG then crashRec.peakLatG = math.abs(gxG) end
    if spdKmh < crashRec.minSpd then
      crashRec.minSpd = spdKmh
      crashRec.tStopMs = crashRec.t * 1000
    elseif crashRec.tStopMs > 0 and spdKmh > crashRec.reboundSpd then
      crashRec.reboundSpd = spdKmh
    end
    if crashRec.t >= 1.2 then
      crashRec.active = false
      crashRec.done = true
      crashRec.cooldown = 3.5
      logCrashReport("CRASH")
      startWobbleAudit("CRASH_WOBBLE", 1.0)
    end
  end
end

local WHEEL_DEFS = {
  {id = "FL", nIn = "fw1l", nOut = "fw1ll", isLeft = true},
  {id = "FR", nIn = "fw1r", nOut = "fw1rr", isLeft = false},
  {id = "RL", nIn = "rw1l", nOut = "rw1ll", isLeft = true},
  {id = "RR", nIn = "rw1r", nOut = "rw1rr", isLeft = false},
}

local function startWheelDiag(dur)
  wheelDiagBuf = {t = 0, dur = dur or 1.0, n = 0, spdSum = 0, w = {}}
  for _, wd in ipairs(WHEEL_DEFS) do
    wheelDiagBuf.w[wd.id] = {toe = {}, camb = {}}
  end
end

local function stepWheelDiag(dt, spdKmh)
  local b = wheelDiagBuf
  if not b then return end
  if crashRec.active then
    wheelDiagBuf = nil
    return
  end
  b.t = b.t + dt
  b.n = b.n + 1
  b.spdSum = b.spdSum + spdKmh

  for _, wd in ipairs(WHEEL_DEFS) do
    local rec = b.w[wd.id]
    local toe, camb = wheelAngles(wd.nIn, wd.nOut, wd.isLeft)
    rec.toe[b.n] = toe
    rec.camb[b.n] = camb
  end

  if b.t >= b.dur and b.n >= 10 then
    local avgSpd = b.spdSum / b.n
    local wheelHz = (avgSpd / 3.6) / (2 * math.pi * 0.3498)
    log("I", "bmwi3_debug", string.format("WHEEL_DIAG spd=%.1fkm/h (1xRev=%.1fHz)", avgSpd, wheelHz))
    for _, wd in ipairs(WHEEL_DEFS) do
      local rec = b.w[wd.id]
      local toeP2P, _, toeZc = stats1d(rec.toe)
      local cambP2P = select(1, stats1d(rec.camb))
      local toeHz = toeZc / (2 * b.t)
      log("I", "bmwi3_debug", string.format(
        "WHEEL_DIAG %s | knuckle(toeP2P=%.2fdeg cambP2P=%.2fdeg f=%.1fHz)",
        wd.id, toeP2P, cambP2P, toeHz))
    end
    wheelDiagBuf = nil
  end
end

local function initData()
  nodeByName, spawnPos, beamByPair, refLen = {}, {}, {}, {}
  closureMeta, closureWatch = {}, {}
  beamMeta, zoneStats, bgTotal, bgBroken, bgFirstMs, dgTriggered = {}, {}, {}, {}, {}, {}
  crashRec = {
    active = false, done = false, t = 0, preSpd = 0, preBuf = {},
    impactSpd = 0, peakG = 0, peakLongG = 0, peakLatG = 0,
    peakGx = 0, peakGy = 0, minSpd = 999, reboundSpd = 0, tStopMs = 0,
    lastEvents = 0, simTime = 0,
  }
  testRunner = nil
  wobbleAudit = nil
  wheelDiagBuf = nil
  bandBuf = nil
  bandCooldown = {}
  beamEventCount, brokenCount, deformedCount = 0, 0, 0
  spawnAuditDone, spawnTimer = false, 0
  summaryTimer, anomTimer = 0, 0
  resetFfbBuf()

  if v and v.data and v.data.nodes then
    for cid, n in pairs(v.data.nodes) do
      if type(n) == "table" and n.name then
        nodeByName[n.name] = cid
        if n.pos and n.pos.x then
          spawnPos[n.name] = vec3(n.pos.x, n.pos.y, n.pos.z)
        else
          local p = obj:getNodePosition(cid)
          if p then spawnPos[n.name] = vec3(p.x, p.y, p.z) end
        end
      end
    end
  end
  if v and v.data and v.data.beams then
    for cid, b in pairs(v.data.beams) do
      if type(b) == "table" and b.id1 and b.id2 then
        local k = pairKey(b.id1, b.id2)
        if not beamByPair[k] then
          beamByPair[k] = cid
          refLen[cid] = obj:getBeamRefLength(cid)
        end
        local n1 = v.data.nodes[b.id1] and v.data.nodes[b.id1].name or ""
        local n2 = v.data.nodes[b.id2] and v.data.nodes[b.id2].name or ""
        local bg = (type(b.breakGroup) == "string" and b.breakGroup ~= "") and b.breakGroup or nil
        local dg = (type(b.deformGroup) == "string" and b.deformGroup ~= "") and b.deformGroup or nil
        beamMeta[cid] = {
          zone = classifyZone(n1, n2), bg = bg, dg = dg,
          trig = tonumber(b.deformationTriggerRatio) or 0.02,
        }
        if bg then bgTotal[bg] = (bgTotal[bg] or 0) + 1 end
      end
    end
  end

  for _, def in ipairs(CLOSURES) do
    local pSet = {}
    for _, nn in ipairs(def.panelNodes) do
      if nodeByName[nn] then pSet[nodeByName[nn]] = true end
    end
    local pBeams = {}
    if v and v.data and v.data.beams then
      for cid, b in pairs(v.data.beams) do
        if type(b) == "table" and pSet[b.id1] and pSet[b.id2] then
          table.insert(pBeams, cid)
        end
      end
    end
    local ang0, dz0 = 0, 0
    if spawnPos[def.h0] and spawnPos[def.h1] and spawnPos[def.bref] and spawnPos[def.edge] then
      ang0 = signedHingeAngleDeg(spawnPos[def.h0], spawnPos[def.h1], spawnPos[def.bref], spawnPos[def.edge])
      dz0 = spawnPos[def.edge].z - spawnPos[def.h0].z
    end
    closureMeta[def.id] = {ang0 = ang0, dz0 = dz0, panelBeams = pBeams}
    local st = getCouplerState(def.ctrl)
    closureWatch[def.id] = {lastState = st, peakDeg = 0, settleTimer = nil}
  end

  motor = powertrain and powertrain.getDevice("rearMotor") or nil
  battery = energyStorage and energyStorage.getStorage("mainBattery") or nil
  resetBench()
  initialized = true
  log("I", "bmwi3_debug", "READY | commands: bmwi3_debug.check() | frontAudit() | crashReport() | wobble() | wheelDiag() | checkGlass() | testClosures() | summary()")
end

local function onBeamBroke(id, energy)
  brokenCount = brokenCount + 1
  local meta = beamMeta[id]
  if meta then
    local zs = zoneStats[meta.zone]
    if not zs then zs = {deformed = 0, broken = 0}; zoneStats[meta.zone] = zs end
    zs.broken = zs.broken + 1
    if meta.bg then
      bgBroken[meta.bg] = (bgBroken[meta.bg] or 0) + 1
      if not bgFirstMs[meta.bg] then bgFirstMs[meta.bg] = crashRec.active and (crashRec.t * 1000) or 0 end
    end
    if meta.dg and not dgTriggered[meta.dg] then
      dgTriggered[meta.dg] = crashRec.active and (crashRec.t * 1000) or 0
    end
  end
  if beamEventCount > 15 or not v or not v.data or not v.data.beams then return end
  local b = v.data.beams[id]
  if not b then return end
  local n1 = v.data.nodes[b.id1] and v.data.nodes[b.id1].name or tostring(b.id1)
  local n2 = v.data.nodes[b.id2] and v.data.nodes[b.id2].name or tostring(b.id2)
  beamEventCount = beamEventCount + 1
  log("W", "bmwi3_debug", string.format("BEAM_BROKE %s - %s (energy=%.0f bg=%s)", n1, n2, energy or 0, meta and meta.bg or "-"))
end

local function onBeamDeformed(id, ratio)
  deformedCount = deformedCount + 1
  local meta = beamMeta[id]
  if meta then
    local zs = zoneStats[meta.zone]
    if not zs then zs = {deformed = 0, broken = 0}; zoneStats[meta.zone] = zs end
    zs.deformed = zs.deformed + 1
    if meta.dg and not dgTriggered[meta.dg] and math.abs(1 - (ratio or 1)) >= meta.trig then
      dgTriggered[meta.dg] = crashRec.active and (crashRec.t * 1000) or 0
    end
  end
  if beamEventCount > 15 or not v or not v.data or not v.data.beams then return end
  local b = v.data.beams[id]
  if not b then return end
  local n1 = v.data.nodes[b.id1] and v.data.nodes[b.id1].name or tostring(b.id1)
  local n2 = v.data.nodes[b.id2] and v.data.nodes[b.id2].name or tostring(b.id2)
  local interesting = n1:match("^[fr][wkms]") or n2:match("^[fr][wkms]") or
    n1:match("^r[td]r") or n2:match("^r[td]r") or
    n1:match("^d[fr]") or n2:match("^d[fr]") or
    n1:match("^tg") or n2:match("^tg") or
    n1:match("^hd") or n2:match("^hd") or
    n1:match("^bf") or n2:match("^bf") or
    n1:match("^fn") or n2:match("^fn") or
    n1:match("^mi") or n2:match("^mi")
  if interesting then
    beamEventCount = beamEventCount + 1
    log("W", "bmwi3_debug", string.format("BEAM_DEFORM %s - %s (ratio=%.4f)", n1, n2, ratio or 0))
  end
end

local function updateGFX(dt)
  if not initialized or dt <= 0 then return end
  local ok, err = pcall(function()
    if not spawnAuditDone then
      spawnTimer = spawnTimer + dt
      if spawnTimer >= 1.5 then
        spawnAuditDone = true
        logFullCheck("SPAWN")
      end
    end

    stepTestRunner(dt)
    stepClosureWatcher(dt)

    local pos = obj:getPosition()
    local dPos = vec3(pos.x - bench.lastPos.x, pos.y - bench.lastPos.y, pos.z - bench.lastPos.z)
    local stepM = dPos:length()
    if stepM < 5 then bench.distM = bench.distM + stepM end
    bench.lastPos:set(pos.x, pos.y, pos.z)

    local vel = obj:getVelocity()
    local spdMs = vel:length()
    local spdKmh = spdMs * 3.6
    stepCrashRecorder(dt, spdKmh)
    stepWobbleAudit(dt)
    stepWheelDiag(dt, spdKmh)
    local thr = electrics.values.throttle or 0
    local brk = electrics.values.brake or 0
    local thrIn = electrics.values.throttle_input or thr
    local brkIn = electrics.values.brake_input or brk
    local curRegenKw = 0

    if spdKmh > bench.maxSpeedKmh then bench.maxSpeedKmh = spdKmh end

    local curDriveKw = 0
    if motor then
      local trq = motor.outputTorque1 or 0
      local av = motor.outputAV1 or 0
      local kw = (trq * av) / 1000
      if trq > bench.peakTorqueNm then bench.peakTorqueNm = trq end
      if kw > bench.peakDriveKw then bench.peakDriveKw = kw end
      if kw < -bench.peakRegenKw then bench.peakRegenKw = -kw end
      if kw < 0 then curRegenKw = -kw end
      curDriveKw = kw
    end

    local alpha = math.min(1, dt / 0.4)
    bench.latGSmooth = bench.latGSmooth + alpha * (math.abs((sensors.gx or 0) / 9.81) - bench.latGSmooth)
    if spdKmh > 25 and bench.latGSmooth > bench.peakLatG then
      bench.peakLatG = bench.latGSmooth
      local right = obj:getDirectionVectorRight()
      bench.rollAtPeakLatG = math.abs(math.deg(math.asin(math.max(-1, math.min(1, right.z)))))
    end

    local fwd = obj:getDirectionVector()
    local fwdSpd = vel:dot(fwd)
    local fwdDecelG = bench.prevFwdSpd and math.max(0, (bench.prevFwdSpd - fwdSpd) / (dt * 9.81)) or 0
    bench.prevFwdSpd = fwdSpd
    local opAlpha = math.min(1, dt / 0.25)
    local gearIdx = electrics.values.gearIndex or 1
    local coasting = (fwdSpd > 3.5 and gearIdx ~= 0 and thrIn < 0.02 and brkIn < 0.02 and not crashRec.active and bench.latGSmooth < 0.25)
    if coasting then
      bench.onePedalSmooth = bench.onePedalSmooth + opAlpha * (fwdDecelG - bench.onePedalSmooth)
      if bench.onePedalSmooth > bench.peakOnePedalG and bench.onePedalSmooth < 0.5 then
        bench.peakOnePedalG = bench.onePedalSmooth
      end
      if not bench.opActive and spdKmh >= 45 then
        bench.opActive = true
        bench.opStartSpd = spdKmh
        bench.opTime = 0
        bench.opPeakG = 0
        bench.opPeakKw = 0
        bench.opMaxBrk = 0
      end
      if bench.opActive then
        bench.opTime = bench.opTime + dt
        if bench.onePedalSmooth > bench.opPeakG then bench.opPeakG = bench.onePedalSmooth end
        if curRegenKw > bench.opPeakKw then bench.opPeakKw = curRegenKw end
        if brk > bench.opMaxBrk then bench.opMaxBrk = brk end
      end
    else
      if bench.opActive then
        local dSpd = bench.opStartSpd - spdKmh
        if bench.opTime >= 1.5 and dSpd >= 20 then
          local avgG = (dSpd / 3.6) / (bench.opTime * 9.81)
          log("I", "bmwi3_debug", string.format(
            "BENCH_ONEPEDAL %.1f->%.1fkm/h in %.2fs | avg=%.2fg peak=%.2fg (real 0.13-0.18g) | regen=%.1fkW(50) blendBrk=%.2f",
            bench.opStartSpd, spdKmh, bench.opTime, avgG, bench.opPeakG, bench.opPeakKw, bench.opMaxBrk))
        end
        bench.opActive = false
      end
      bench.onePedalSmooth = 0
    end

    if spdKmh < 0.8 and thrIn < 0.1 then
      bench.accelState = "armed"
      bench.accelTime = 0
      bench.t60 = nil
      bench.accelSlipSum = 0
      bench.accelSamples = 0
    elseif bench.accelState == "armed" and thrIn >= 0.85 and brkIn < 0.1 then
      bench.accelState = "running"
      bench.accelTime = 0
    elseif bench.accelState == "running" then
      bench.accelTime = bench.accelTime + dt
      if (bench.accelTime > 0.3 and thrIn < 0.70) or brkIn > 0.1 or bench.accelTime > 15 then
        bench.accelState = "idle"
      else
        local wSpd = (electrics.values.wheelspeed or 0) * 3.6
        if spdKmh > 5 then
          bench.accelSlipSum = bench.accelSlipSum + math.max(0, wSpd - spdKmh) / math.max(10, spdKmh)
          bench.accelSamples = bench.accelSamples + 1
        end
        if not bench.t60 and spdKmh >= 60 then
          bench.t60 = bench.accelTime
          log("I", "bmwi3_debug", string.format("BENCH_0_60  time=%.2fs (real 3.8s)", bench.t60))
        end
        if spdKmh >= 100 then
          local avgSlip = bench.accelSamples > 0 and (bench.accelSlipSum / bench.accelSamples * 100) or 0
          log("I", "bmwi3_debug", string.format(
            "BENCH_0_100 time=%.2fs (real 7.3s) | 0-60=%.2fs (3.8s) | 60-100=%.2fs (3.8s) | avgWheelspin=%.0f%% | peakPwr=%.1fkW",
            bench.accelTime, bench.t60 or 0, bench.t60 and (bench.accelTime - bench.t60) or 0, avgSlip, bench.peakDriveKw))
          bench.accelState = "done"
        end
      end
    end

    -- 80-120 km/h passing benchmark (WOT)
    if spdKmh < 78 then
      bench.passState = "armed"
      bench.passTime = 0
      bench.passPeakKw = 0
    elseif bench.passState == "armed" and spdKmh >= 80 and thrIn >= 0.85 and brkIn < 0.1 then
      bench.passState = "running"
      bench.passTime = 0
      bench.passPeakKw = curDriveKw
    elseif bench.passState == "running" then
      bench.passTime = bench.passTime + dt
      if curDriveKw > bench.passPeakKw then bench.passPeakKw = curDriveKw end
      if thrIn < 0.75 or brkIn > 0.1 or bench.passTime > 12 then
        bench.passState = "idle"
      elseif spdKmh >= 120 then
        log("I", "bmwi3_debug", string.format(
          "BENCH_80_120 time=%.2fs (real 5.1s) | peakPwr=%.1fkW",
          bench.passTime, bench.passPeakKw))
        bench.passState = "done"
      end
    end

    -- Steady-state highway cruise & aero lift benchmark (>=80 km/h, +-3 km/h for 4s, level straight)
    if bench.cruiseCooldown > 0 then bench.cruiseCooldown = bench.cruiseCooldown - dt end
    local levelRoad = math.abs(fwd.z) < 0.026
    local steadyOk = (spdKmh >= 80 and brkIn < 0.05 and bench.latGSmooth < 0.15 and levelRoad and not crashRec.active and bench.cruiseCooldown <= 0)
    if steadyOk then
      if bench.cruiseN == 0 or math.abs(spdKmh - bench.cruiseSpd0) > 3.0 then
        bench.cruiseT = 0
        bench.cruiseSpd0 = spdKmh
        bench.cruiseSpdSum = 0
        bench.cruiseKwSum = 0
        bench.cruiseLoadFSum = 0
        bench.cruiseLoadRSum = 0
        bench.cruiseN = 0
      end
      local lf, lr = 0, 0
      if wheels and wheels.wheels then
        for _, w in pairs(wheels.wheels) do
          if w.name == "FL" or w.name == "FR" then lf = lf + math.abs(w.downForce or 0)
          elseif w.name == "RL" or w.name == "RR" then lr = lr + math.abs(w.downForce or 0) end
        end
      end
      bench.cruiseT = bench.cruiseT + dt
      bench.cruiseN = bench.cruiseN + 1
      bench.cruiseSpdSum = bench.cruiseSpdSum + spdKmh
      bench.cruiseKwSum = bench.cruiseKwSum + curDriveKw
      bench.cruiseLoadFSum = bench.cruiseLoadFSum + lf
      bench.cruiseLoadRSum = bench.cruiseLoadRSum + lr
      if bench.cruiseT >= 4.0 and bench.cruiseN >= 20 then
        local avgSpd = bench.cruiseSpdSum / bench.cruiseN
        local avgKw = bench.cruiseKwSum / bench.cruiseN
        local elecKw = avgKw / 0.92
        local cons = avgSpd > 1 and (elecKw / avgSpd * 100) or 0
        local estRange = cons > 0.1 and (37.9 / cons * 100) or 0
        local vMs = avgSpd / 3.6
        local wheelN = (avgKw * 1000 * 0.96) / math.max(1, vMs)
        local estAeroN = math.max(0, wheelN - 0.0085 * bench.spawnMassKg * 9.81)
        local estCdA = estAeroN / (0.5 * 1.225 * vMs * vMs)
        local dLoadF = (bench.cruiseLoadFSum / bench.cruiseN) - bench.spawnLoadF
        local dLoadR = (bench.cruiseLoadRSum / bench.cruiseN) - bench.spawnLoadR
        log("I", "bmwi3_debug", string.format(
          "BENCH_CRUISE spd=%.1fkm/h | pwr=%.1fkW cons=%.1fkWh/100km (real 13-16@100) range=%.0fkm | estCdA=%.2fm2 (real 0.69) | dLoad(N) F=%+.0f R=%+.0f",
          avgSpd, elecKw, cons, estRange, estCdA, dLoadF, dLoadR))
        bench.cruiseN = 0
        bench.cruiseCooldown = 6.0
      end
    elseif bench.cruiseN > 0 then
      bench.cruiseN = 0
    end

    -- Neutral coast-down aero/rolling fit (shift to N at >=100 km/h, coast down >=25 km/h)
    local inNeutralCoast = (spdKmh >= 40 and gearIdx == 0 and thrIn < 0.02 and brkIn < 0.02 and levelRoad and bench.latGSmooth < 0.15 and not crashRec.active)
    if not bench.coastActive then
      if inNeutralCoast and spdKmh >= 100 then
        bench.coastActive = true
        bench.coastStartSpd = spdKmh
        bench.coastS1, bench.coastSx, bench.coastSxx, bench.coastSy, bench.coastSxy = 0, 0, 0, 0, 0
        bench.coastPrevV = fwdSpd
        bench.coastT = 0
      end
    else
      if inNeutralCoast and fwdSpd > 10 then
        bench.coastT = bench.coastT + dt
        if bench.coastPrevV then
          local decel = (bench.coastPrevV - fwdSpd) / dt
          if decel > 0.02 and decel < 2.0 then
            local x = fwdSpd * fwdSpd
            bench.coastS1 = bench.coastS1 + 1
            bench.coastSx = bench.coastSx + x
            bench.coastSxx = bench.coastSxx + x * x
            bench.coastSy = bench.coastSy + decel
            bench.coastSxy = bench.coastSxy + x * decel
          end
        end
        bench.coastPrevV = fwdSpd
      else
        if bench.coastS1 >= 40 and (bench.coastStartSpd - spdKmh) >= 25 then
          local denom = bench.coastS1 * bench.coastSxx - bench.coastSx * bench.coastSx
          if math.abs(denom) > 1e-6 then
            local slope = (bench.coastS1 * bench.coastSxy - bench.coastSx * bench.coastSy) / denom
            local inter = (bench.coastSy - slope * bench.coastSx) / bench.coastS1
            local cda = slope * bench.spawnMassKg / (0.5 * 1.225)
            local crr = inter / 9.81
            log("I", "bmwi3_debug", string.format(
              "BENCH_COAST %.0f->%.0fkm/h (%.1fs) | CdA=%.3fm2 (real 0.690, Cd=%.3f) | Crr=%.4f (real ~0.0085)",
              bench.coastStartSpd, spdKmh, bench.coastT, cda, cda / 2.38, crr))
          end
        end
        bench.coastActive = false
      end
    end

    -- Hard braking benchmark (triggers from >=55 km/h with >50% brake pedal)
    if not bench.brakeActive and spdKmh >= 55 and brkIn > 0.5 and not crashRec.active then
      bench.brakeActive = true
      bench.brakeStartPos = vec3(pos.x, pos.y, pos.z)
      bench.brakeStartSpeed = spdKmh
      bench.brakeStartHeading = vec3(fwd.x, fwd.y, 0):normalized()
      bench.brakePeakG = 0
      bench.brakeTime = 0
      bench.brakeAbsTime = 0
      bench.brakeMaxYawDeg = 0
      bench.brakeMaxSlip = {FL = 0, FR = 0, RL = 0, RR = 0}
      bench.brakeMaxTempF = 0
      bench.brakeMaxTempR = 0
    elseif bench.brakeActive then
      bench.brakeTime = bench.brakeTime + dt
      if isTruthy(electrics.values.absActive) then bench.brakeAbsTime = bench.brakeAbsTime + dt end
      local decelG = math.abs((sensors.gy or 0) / 9.81)
      if decelG > bench.brakePeakG and decelG < 2.5 then bench.brakePeakG = decelG end
      local curH = vec3(fwd.x, fwd.y, 0)
      if curH:length() > 1e-4 and bench.brakeStartHeading then
        curH:normalize()
        local yawD = math.deg(math.acos(math.max(-1, math.min(1, curH:dot(bench.brakeStartHeading)))))
        if yawD > bench.brakeMaxYawDeg then bench.brakeMaxYawDeg = yawD end
      end
      if wheels and wheels.wheels and spdMs > 5.0 then
        for _, w in pairs(wheels.wheels) do
          if w.name and bench.brakeMaxSlip[w.name] ~= nil then
            local wSpd = math.abs((w.angularVelocity or 0) * (w.radius or 0.35))
            local slip = math.max(0, math.min(1, (spdMs - wSpd) / spdMs))
            if slip > bench.brakeMaxSlip[w.name] then bench.brakeMaxSlip[w.name] = slip end
            local temp = w.brakeCoreTemperature or 0
            if w.name:sub(1, 1) == "F" and temp > bench.brakeMaxTempF then bench.brakeMaxTempF = temp end
            if w.name:sub(1, 1) == "R" and temp > bench.brakeMaxTempR then bench.brakeMaxTempR = temp end
          end
        end
      end
      if spdKmh < 1.0 then
        local stopM = vec3(pos.x - bench.brakeStartPos.x, pos.y - bench.brakeStartPos.y, 0):length()
        local norm100 = stopM * (100 / bench.brakeStartSpeed) ^ 2
        local avgG = (bench.brakeStartSpeed / 3.6) / (math.max(0.05, bench.brakeTime) * 9.81)
        local absPct = bench.brakeTime > 0 and (bench.brakeAbsTime / bench.brakeTime * 100) or 0
        local ms = bench.brakeMaxSlip
        log("I", "bmwi3_debug", string.format(
          "BENCH_BRAKE from=%.1fkm/h dist=%.1fm (norm100=%.1fm, real 35.5m) | avg=%.2fg peak=%.2fg | ABS=%.0f%% yaw=%.1fdeg | maxSlip FL=%.0f%% FR=%.0f%% RL=%.0f%% RR=%.0f%% | rotorC F=%.0f R=%.0f",
          bench.brakeStartSpeed, stopM, norm100, avgG, bench.brakePeakG, absPct, bench.brakeMaxYawDeg,
          ms.FL * 100, ms.FR * 100, ms.RL * 100, ms.RR * 100, bench.brakeMaxTempF, bench.brakeMaxTempR))
        bench.brakeActive = false
      elseif brkIn < 0.2 or crashRec.active then
        bench.brakeActive = false
      end
    end

    -- Suspension health guard
    local flSteer, flCamb = wheelAngles("fw1l", "fw1ll", true)
    local frSteer, frCamb = wheelAngles("fw1r", "fw1rr", false)
    local rlToe, rlCamb = wheelAngles("rw1l", "rw1ll", true)
    local rrToe, rrCamb = wheelAngles("rw1r", "rw1rr", false)
    bench.maxFrontSteer = math.max(bench.maxFrontSteer, math.abs(flSteer), math.abs(frSteer))
    bench.maxRearToe = math.max(bench.maxRearToe, math.abs(rlToe), math.abs(rrToe))
    bench.maxRearCamb = math.max(bench.maxRearCamb, math.abs(rlCamb), math.abs(rrCamb))

    -- Steady-state skidpad / cornering balance benchmark (>=0.45g sustained for >=2.5s)
    local inSkid = (spdKmh >= 30 and bench.latGSmooth >= 0.45 and not crashRec.active and brkIn < 0.2)
    if inSkid then
      if not bench.skidActive then
        bench.skidActive = true
        bench.skidTime = 0
        bench.skidLatSum = 0
        bench.skidLatPeak = 0
        bench.skidRollSum = 0
        bench.skidSpdSum = 0
        bench.skidUsDegSum = 0
        bench.skidEscTime = 0
        bench.skidMaxRearToe = 0
        bench.skidSamples = 0
      end
      bench.skidTime = bench.skidTime + dt
      bench.skidSamples = bench.skidSamples + 1
      bench.skidLatSum = bench.skidLatSum + bench.latGSmooth
      if bench.latGSmooth > bench.skidLatPeak then bench.skidLatPeak = bench.latGSmooth end
      local rightV = obj:getDirectionVectorRight()
      local rollDeg = math.abs(math.deg(math.asin(math.max(-1, math.min(1, rightV.z)))))
      bench.skidRollSum = bench.skidRollSum + rollDeg
      bench.skidSpdSum = bench.skidSpdSum + spdKmh
      local avgSteerDeg = (math.abs(flSteer) + math.abs(frSteer)) * 0.5
      local ackNeutDeg = math.deg(math.atan((bench.latGSmooth * 9.81 * 2.570) / math.max(25, spdMs * spdMs)))
      bench.skidUsDegSum = bench.skidUsDegSum + (avgSteerDeg - ackNeutDeg)
      if isTruthy(electrics.values.escActive) or isTruthy(electrics.values.tcsActive) then
        bench.skidEscTime = bench.skidEscTime + dt
      end
      bench.skidMaxRearToe = math.max(bench.skidMaxRearToe, math.abs(rlToe), math.abs(rrToe))
    elseif bench.skidActive then
      if bench.skidTime >= 2.5 and bench.skidSamples >= 20 then
        local avgLat = bench.skidLatSum / bench.skidSamples
        local avgRoll = bench.skidRollSum / bench.skidSamples
        local avgSpd = bench.skidSpdSum / bench.skidSamples
        local avgUs = bench.skidUsDegSum / bench.skidSamples
        local escPct = bench.skidEscTime / bench.skidTime * 100
        local bal = avgUs > 1.0 and string.format("UNDERSTEER(+%.1fdeg)", avgUs)
          or (avgUs < -1.0 and string.format("OVERSTEER(%.1fdeg)", avgUs) or string.format("NEUTRAL(%+.1fdeg)", avgUs))
        log("I", "bmwi3_debug", string.format(
          "BENCH_SKIDPAD %.1fs @ %.1fkm/h | avg=%.2fg peak=%.2fg (real 0.77-0.80g) | roll=%.1fdeg | %s | DSC/TC=%.0f%% | maxRToe=%.2fdeg",
          bench.skidTime, avgSpd, avgLat, bench.skidLatPeak, avgRoll, bal, escPct, bench.skidMaxRearToe))
      end
      bench.skidActive = false
    end

    anomTimer = anomTimer + dt
    if anomTimer >= 0.5 and spdKmh > 1.5 then
      if math.abs(flSteer) > 48 or math.abs(frSteer) > 48 or math.abs(flCamb) > 16 or math.abs(frCamb) > 16 then
        anomTimer = 0
        log("W", "bmwi3_debug", string.format(
          "FRONT_INVERT spd=%.1f | FL(steer=%.1f camb=%.1f hyd=%.3f) FR(steer=%.1f camb=%.1f hyd=%.3f)",
          spdKmh, flSteer, flCamb, beamRatio("fksl", "frkl"), frSteer, frCamb, beamRatio("fksr", "frkr")))
      elseif math.abs(rlToe) > 3.0 or math.abs(rrToe) > 3.0 or math.abs(rlCamb) > 5.0 or math.abs(rrCamb) > 5.0 then
        anomTimer = 0
        log("W", "bmwi3_debug", string.format(
          "REAR_ANOM spd=%.1f thr=%.2f | RL(toe=%.2f camb=%.2f hs=%.4f) RR(toe=%.2f camb=%.2f hs=%.4f)",
          spdKmh, thr, rlToe, rlCamb, beamRatio("rw1l", "rdiff"), rrToe, rrCamb, beamRatio("rw1r", "rdiff")))
      end
    end

    -- Full-lock turning circle benchmark (curb-to-curb diameter from outer front hub path)
    if bench.turnCooldown > 0 then bench.turnCooldown = bench.turnCooldown - dt end
    local strIn = electrics.values.steering_input or 0
    local fwdH = vec3(fwd.x, fwd.y, 0)
    local fwdHLen = fwdH:length()
    if fwdHLen > 1e-4 then fwdH = fwdH / fwdHLen end
    local atFullLock = (spdKmh >= 4 and spdKmh <= 25 and math.abs(strIn) >= 0.92 and brkIn < 0.2 and not crashRec.active and bench.turnCooldown <= 0)
    if atFullLock then
      local dir = strIn > 0 and 1 or -1
      local absL, absR = math.abs(flSteer), math.abs(frSteer)
      local outerNode = (absL <= absR) and "fw1ll" or "fw1rr"
      local outerDeg = math.min(absL, absR)
      local innerDeg = math.max(absL, absR)
      local pOuterRel = safeNodePos(outerNode)
      local pOuter = pOuterRel and (pos + pOuterRel) or nil
      if not bench.turnActive or bench.turnDir ~= dir then
        bench.turnActive = true
        bench.turnDir = dir
        bench.turnSide = (absL <= absR) and "R" or "L"
        bench.turnYawRad = 0
        bench.turnArcM = 0
        bench.turnPrevFwd = vec3(fwdH.x, fwdH.y, 0)
        bench.turnPrevOuter = pOuter and vec3(pOuter.x, pOuter.y, 0) or nil
        bench.turnOuterPts = pOuter and {vec3(pOuter.x, pOuter.y, 0)} or {}
        bench.turnOutSum = 0
        bench.turnInSum = 0
        bench.turnSpdSum = 0
        bench.turnN = 0
      else
        if bench.turnPrevFwd and fwdHLen > 1e-4 then
          local crossZ = bench.turnPrevFwd.x * fwdH.y - bench.turnPrevFwd.y * fwdH.x
          local dotXY = bench.turnPrevFwd.x * fwdH.x + bench.turnPrevFwd.y * fwdH.y
          bench.turnYawRad = bench.turnYawRad + math.atan2(crossZ, dotXY)
          bench.turnPrevFwd:set(fwdH.x, fwdH.y, 0)
        end
        if pOuter then
          local curO = vec3(pOuter.x, pOuter.y, 0)
          if bench.turnPrevOuter then
            local ds = (curO - bench.turnPrevOuter):length()
            if ds < 2.0 then bench.turnArcM = bench.turnArcM + ds end
          end
          bench.turnPrevOuter = curO
          if bench.turnN % 4 == 0 then table.insert(bench.turnOuterPts, curO) end
        end
        bench.turnOutSum = bench.turnOutSum + outerDeg
        bench.turnInSum = bench.turnInSum + innerDeg
        bench.turnSpdSum = bench.turnSpdSum + spdKmh
        bench.turnN = bench.turnN + 1
        if math.abs(bench.turnYawRad) >= 2 * math.pi then
          local yawAbs = math.abs(bench.turnYawRad)
          local curbD = 2 * (bench.turnArcM / yawAbs)
          local chordD = 0
          local pts = bench.turnOuterPts
          for i = 1, #pts do
            for j = i + 1, #pts do
              local d = (pts[i] - pts[j]):length()
              if d > chordD then chordD = d end
            end
          end
          local avgOut = bench.turnOutSum / math.max(1, bench.turnN)
          local avgIn = bench.turnInSum / math.max(1, bench.turnN)
          local avgSpd = bench.turnSpdSum / math.max(1, bench.turnN)
          local ack = (avgOut > 5 and avgIn > 5) and (100 * (1 / math.tan(math.rad(avgOut)) - 1 / math.tan(math.rad(avgIn))) / (1.571 / 2.570)) or 0
          log("I", "bmwi3_debug", string.format(
            "BENCH_TURN dir=%s %.0fdeg @ %.1fkm/h | curbD=%.2fm (chord=%.2fm, real 9.86m) | outer=%.1fdeg inner=%.1fdeg Ack=%.0f%%",
            bench.turnSide or "?", math.deg(yawAbs), avgSpd, curbD, chordD, avgOut, avgIn, ack))
          bench.turnActive = false
          bench.turnCooldown = 3.0
        end
      end
    elseif bench.turnActive then
      local yawAbs = math.abs(bench.turnYawRad)
      if yawAbs >= math.pi and bench.turnN >= 20 then
        local curbD = 2 * (bench.turnArcM / yawAbs)
        local chordD = 0
        local pts = bench.turnOuterPts
        for i = 1, #pts do
          for j = i + 1, #pts do
            local d = (pts[i] - pts[j]):length()
            if d > chordD then chordD = d end
          end
        end
        local avgOut = bench.turnOutSum / bench.turnN
        local avgIn = bench.turnInSum / bench.turnN
        local avgSpd = bench.turnSpdSum / bench.turnN
        local ack = (avgOut > 5 and avgIn > 5) and (100 * (1 / math.tan(math.rad(avgOut)) - 1 / math.tan(math.rad(avgIn))) / (1.571 / 2.570)) or 0
        log("I", "bmwi3_debug", string.format(
          "BENCH_TURN dir=%s %.0fdeg @ %.1fkm/h | curbD=%.2fm (chord=%.2fm, real 9.86m) | outer=%.1fdeg inner=%.1fdeg Ack=%.0f%%",
          bench.turnSide or "?", math.deg(yawAbs), avgSpd, curbD, chordD, avgOut, avgIn, ack))
        bench.turnCooldown = 3.0
      end
      bench.turnActive = false
    end

    -- High-speed lane change / moose test benchmark (>=55 km/h, sharp steering / lateral maneuver)
    if bench.lcCooldown > 0 then bench.lcCooldown = bench.lcCooldown - dt end
    local curYawSigned = 0
    if bench.lcPrevFwd and fwdHLen > 1e-4 then
      local crossZ = bench.lcPrevFwd.x * fwdH.y - bench.lcPrevFwd.y * fwdH.x
      local dotXY = bench.lcPrevFwd.x * fwdH.x + bench.lcPrevFwd.y * fwdH.y
      curYawSigned = math.deg(math.atan2(crossZ, dotXY)) / dt
    end
    local curYawDegS = math.abs(curYawSigned)
    if fwdHLen > 1e-4 then
      if bench.lcPrevFwd then bench.lcPrevFwd:set(fwdH.x, fwdH.y, 0) else bench.lcPrevFwd = vec3(fwdH.x, fwdH.y, 0) end
    end
    local instLatG = math.abs((sensors.gx or 0) / 9.81)
    if not bench.lcActive then
      if spdKmh >= 55 and (math.abs(strIn) >= 0.08 or instLatG >= 0.30 or curYawDegS >= 8.0) and not bench.skidActive and not crashRec.active and bench.lcCooldown <= 0 then
        bench.lcActive = true
        bench.lcTime = 0
        bench.lcCalmTime = 0
        bench.lcStartSpd = spdKmh
        bench.lcMinSpd = spdKmh
        bench.lcPeakYawDegS = curYawDegS
        bench.lcPeakLatG = instLatG
        bench.lcPeakRoll = 0
        bench.lcMaxRearToe = 0
        bench.lcEscTime = 0
        bench.lcTcsTime = 0
        bench.lcLastStrSign = curYawSigned ~= 0 and (curYawSigned > 0 and 1 or -1) or (strIn >= 0 and 1 or -1)
        bench.lcSignChanges = 0
      end
    else
      bench.lcTime = bench.lcTime + dt
      if spdKmh < bench.lcMinSpd then bench.lcMinSpd = spdKmh end
      if curYawDegS > bench.lcPeakYawDegS and curYawDegS < 250 then bench.lcPeakYawDegS = curYawDegS end
      if instLatG > bench.lcPeakLatG and instLatG < 3.0 then bench.lcPeakLatG = instLatG end
      local rightV = obj:getDirectionVectorRight()
      local rollDeg = math.abs(math.deg(math.asin(math.max(-1, math.min(1, rightV.z)))))
      if rollDeg > bench.lcPeakRoll then bench.lcPeakRoll = rollDeg end
      bench.lcMaxRearToe = math.max(bench.lcMaxRearToe, math.abs(rlToe), math.abs(rrToe))
      if isTruthy(electrics.values.escActive) then bench.lcEscTime = bench.lcEscTime + dt end
      if isTruthy(electrics.values.tcsActive) then bench.lcTcsTime = bench.lcTcsTime + dt end
      if curYawDegS >= 5.0 then
        local sg = curYawSigned > 0 and 1 or -1
        if sg ~= bench.lcLastStrSign then
          bench.lcSignChanges = bench.lcSignChanges + 1
          bench.lcLastStrSign = sg
        end
      end
      if math.abs(strIn) < 0.04 and curYawDegS < 3.5 and instLatG < 0.15 then
        bench.lcCalmTime = bench.lcCalmTime + dt
      else
        bench.lcCalmTime = 0
      end
      if crashRec.active or bench.lcCalmTime >= 0.6 or bench.lcTime >= 5.0 then
        local activeDur = math.max(0.1, bench.lcTime - bench.lcCalmTime)
        if not crashRec.active and activeDur >= 0.6 and (bench.lcPeakYawDegS >= 8.0 or bench.lcPeakLatG >= 0.35) then
          local kind = bench.lcSignChanges >= 2 and "moose" or (bench.lcSignChanges == 1 and "lanechg" or "swerve")
          local dscPct = math.min(100, bench.lcEscTime / activeDur * 100)
          local tcPct = math.min(100, bench.lcTcsTime / activeDur * 100)
          log("I", "bmwi3_debug", string.format(
            "BENCH_LANECHANGE %s %.0f->%.0fkm/h (%.1fs) | peakYaw=%.1fdeg/s peakLat=%.2fg roll=%.1fdeg | maxRToe=%.2fdeg | DSC=%.0f%% TC=%.0f%%",
            kind, bench.lcStartSpd, bench.lcMinSpd, activeDur,
            bench.lcPeakYawDegS, bench.lcPeakLatG, bench.lcPeakRoll, bench.lcMaxRearToe, dscPct, tcPct))
          bench.lcCooldown = 2.0
        end
        bench.lcActive = false
      end
    end

    stepBandDiag(dt, spdKmh, strIn, flSteer, frSteer, flCamb, frCamb, crashRec.active)

    -- FFB rattle diagnostic (0.6s windows: always <25 km/h when p2p>2%, and >=25 km/h straight when p2p>10%)
    if spdKmh >= 0.1 then
      local n = ffbBuf.n + 1
      ffbBuf.n = n
      ffbBuf.t = ffbBuf.t + dt
      ffbBuf.spdSum = ffbBuf.spdSum + spdKmh
      ffbBuf.strSum = ffbBuf.strSum + strIn
      ffbBuf.ffb[n] = (hydros and hydros.forceAtWheelNorm or 0) * 100
      ffbBuf.dL[n] = beamLenMm("fksl", "frkl")
      ffbBuf.dR[n] = beamLenMm("fksr", "frkr")
      ffbBuf.flS[n] = flSteer
      ffbBuf.frS[n] = frSteer
      if ffbBuf.t >= 0.6 and n >= 10 then
        local avgSpd = ffbBuf.spdSum / n
        local avgStr = ffbBuf.strSum / n
        local ffbP2P, ffbRms, ffbZc = stats1d(ffbBuf.ffb)
        local dLP2P = select(1, stats1d(ffbBuf.dL))
        local dRP2P = select(1, stats1d(ffbBuf.dR))
        local flSP2P = select(1, stats1d(ffbBuf.flS))
        local frSP2P = select(1, stats1d(ffbBuf.frS))
        local ffbHz = ffbZc / (2 * ffbBuf.t)
        local ray28Hz = 28 * ((avgSpd / 3.6) / (2 * math.pi * 0.3498))
        local logLow = (avgSpd < 25 and ffbP2P > 2.0)
        local logHigh = (avgSpd >= 25 and math.abs(avgStr) < 0.15 and ffbP2P > 10.0)
        if logLow or logHigh then
          log("I", "bmwi3_debug", string.format(
            "FFB_DIAG spd=%.1fkm/h str=%.2f | ffbP2P=%.1f%% rms=%.1f%% ffbHz=%.1fHz (28ray=%.1fHz) | hydroP2P=(L:%.2fmm R:%.2fmm) steerP2P=(L:%.2fdeg R:%.2fdeg)",
            avgSpd, avgStr, ffbP2P, ffbRms, ffbHz, ray28Hz, dLP2P, dRP2P, flSP2P, frSP2P))
        end
        resetFfbBuf()
      end
    elseif ffbBuf.n > 0 then
      resetFfbBuf()
    end

    summaryTimer = summaryTimer + dt
    if summaryTimer >= 30 and bench.distM > 20 then
      summaryTimer = 0
      logSummary("SUMMARY")
    end
  end)
  if not ok then
    log("E", "bmwi3_debug", "updateGFX error: " .. tostring(err))
    initialized = false
  end
end

M.onInit = function() pcall(initData) end
M.onReset = function() pcall(initData) end
M.reset = M.onReset
M.updateGFX = updateGFX
M.onBeamBroke = onBeamBroke
M.onBeamDeformed = onBeamDeformed
M.check = function() pcall(logFullCheck, "CHECK") end
M.frontAudit = function() pcall(logFrontAudit, "FRONT_AUDIT") end
M.crashReport = function() pcall(logCrashReport, "REPORT") end
M.wobble = function(dur) pcall(startWobbleAudit, "WOBBLE", tonumber(dur) or 1.0) end
M.wheelDiag = function(dur) pcall(startWheelDiag, tonumber(dur) or 1.0) end
M.checkGlass = function() pcall(inspectGlassMaterials) end
M.testClosures = function() pcall(startClosureTest, nil) end
M.testClosure = function(id) pcall(startClosureTest, id) end
M.summary = function() pcall(logSummary, "SUMMARY") end
M.resetBench = function() pcall(resetBench); log("I", "bmwi3_debug", "benchmarks reset") end

return M
