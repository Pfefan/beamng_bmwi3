local M = {}

local nodeByName = {}
local beamByPair = {}
local refLen = {}
local motor = nil
local battery = nil

local initialized = false
local summaryTimer = 0
local anomTimer = 0
local beamEventCount = 0
local ffbBuf = {t = 0, n = 0, ffb = {}, dL = {}, dR = {}, flS = {}, frS = {}, spdSum = 0, strSum = 0}

local function resetFfbBuf()
  ffbBuf = {t = 0, n = 0, ffb = {}, dL = {}, dR = {}, flS = {}, frS = {}, spdSum = 0, strSum = 0}
end

local function pairKey(a, b)
  return a < b and (a .. ":" .. b) or (b .. ":" .. a)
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
    peakOnePedalG = 0,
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
    brakePeakG = 0,
  }
end

local function pairKey(a, b)
  return a < b and (a .. ":" .. b) or (b .. ":" .. a)
end

local function safeNodePos(name)
  local cid = nodeByName[name]
  return cid and obj:getNodePosition(cid) or nil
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

local function logSummary(tag)
  if not initialized then return end
  local curKwh = battery and (battery.storedEnergy / 3600000) or 0
  local capKwh = battery and (battery.capacity or 37.9) or 37.9
  local usedKwh = math.max(0, bench.startKwh - curKwh)
  local distKm = bench.distM / 1000
  local kwhPer100 = distKm > 0.05 and (usedKwh / distKm * 100) or 0
  local estRange = kwhPer100 > 0.1 and (capKwh / kwhPer100 * 100) or 0

  log("I", "bmwi3_debug", string.format(
    "%s dist=%.2fkm | maxSpd=%.1f(150) | pwr=%.1fkW(125) trq=%.0fNm(250) regen=%.1fkW(50) 1ped=%.2fg | latG=%.2fg@roll=%.1fdeg(0.80-0.84g) | maxRearToe=%.2f maxRearCamb=%.2f maxFSteer=%.1f | cons=%.1fkWh/100km(13-16) range=%.0fkm(285-310) soc=%.1f%%",
    tag or "SUMMARY", distKm, bench.maxSpeedKmh,
    bench.peakDriveKw, bench.peakTorqueNm, bench.peakRegenKw, bench.peakOnePedalG,
    bench.peakLatG, bench.rollAtPeakLatG,
    bench.maxRearToe, bench.maxRearCamb, bench.maxFrontSteer,
    kwhPer100, estRange, capKwh > 0 and (curKwh / capKwh * 100) or 0))
end

local function initData()
  nodeByName, beamByPair, refLen = {}, {}, {}
  beamEventCount = 0
  summaryTimer = 0
  anomTimer = 0
  resetFfbBuf()

  if v and v.data and v.data.nodes then
    for cid, n in pairs(v.data.nodes) do
      if type(n) == "table" and n.name then nodeByName[n.name] = cid end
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
      end
    end
  end

  motor = powertrain and powertrain.getDevice("rearMotor") or nil
  battery = energyStorage and energyStorage.getStorage("mainBattery") or nil
  resetBench()
  initialized = true
  log("I", "bmwi3_debug", "READY | auto-benchmarks: 0-60/0-100, 100-0 brake, peak kW/Nm/regen/latG, kWh/100km | commands: bmwi3_debug.summary(), bmwi3_debug.resetBench()")
end

local function onBeamBroke(id, energy)
  if beamEventCount > 30 or not v or not v.data or not v.data.beams then return end
  local b = v.data.beams[id]
  if not b then return end
  local n1 = v.data.nodes[b.id1] and v.data.nodes[b.id1].name or tostring(b.id1)
  local n2 = v.data.nodes[b.id2] and v.data.nodes[b.id2].name or tostring(b.id2)
  beamEventCount = beamEventCount + 1
  log("W", "bmwi3_debug", string.format("BEAM_BROKE %s - %s (energy=%.0f)", n1, n2, energy or 0))
end

local function onBeamDeformed(id, ratio)
  if beamEventCount > 30 or not v or not v.data or not v.data.beams then return end
  local b = v.data.beams[id]
  if not b then return end
  local n1 = v.data.nodes[b.id1] and v.data.nodes[b.id1].name or tostring(b.id1)
  local n2 = v.data.nodes[b.id2] and v.data.nodes[b.id2].name or tostring(b.id2)
  if n1:match("^[fr][wkms]") or n2:match("^[fr][wkms]") or n1:match("^r[td]r") or n2:match("^r[td]r") then
    beamEventCount = beamEventCount + 1
    log("W", "bmwi3_debug", string.format("BEAM_DEFORM %s - %s (ratio=%.4f)", n1, n2, ratio or 0))
  end
end

local function updateGFX(dt)
  if not initialized or dt <= 0 then return end
  local ok, err = pcall(function()
    local pos = obj:getPosition()
    local dPos = vec3(pos.x - bench.lastPos.x, pos.y - bench.lastPos.y, pos.z - bench.lastPos.z)
    local stepM = dPos:length()
    if stepM < 5 then bench.distM = bench.distM + stepM end
    bench.lastPos:set(pos.x, pos.y, pos.z)

    local vel = obj:getVelocity()
    local spdMs = vel:length()
    local spdKmh = spdMs * 3.6
    local thr = electrics.values.throttle or 0
    local brk = electrics.values.brake or 0

    if spdKmh > bench.maxSpeedKmh then bench.maxSpeedKmh = spdKmh end

    if motor then
      local trq = motor.outputTorque1 or 0
      local av = motor.outputAV1 or 0
      local kw = (trq * av) / 1000
      if trq > bench.peakTorqueNm then bench.peakTorqueNm = trq end
      if kw > bench.peakDriveKw then bench.peakDriveKw = kw end
      if kw < -bench.peakRegenKw then bench.peakRegenKw = -kw end
    end

    local alpha = math.min(1, dt / 0.4)
    bench.latGSmooth = bench.latGSmooth + alpha * (math.abs((sensors.gx or 0) / 9.81) - bench.latGSmooth)
    if spdKmh > 25 and bench.latGSmooth > bench.peakLatG then
      bench.peakLatG = bench.latGSmooth
      local right = obj:getDirectionVectorRight()
      bench.rollAtPeakLatG = math.abs(math.deg(math.asin(math.max(-1, math.min(1, right.z)))))
    end
    if spdKmh > 15 and thr < 0.02 and brk < 0.02 then
      local decelG = math.abs((sensors.gy or 0) / 9.81)
      if decelG > bench.peakOnePedalG and decelG < 0.8 then bench.peakOnePedalG = decelG end
    end

    -- 0-60 / 0-100 km/h benchmark
    if spdKmh < 0.8 and thr < 0.1 then
      bench.accelState = "armed"
      bench.accelTime = 0
      bench.t60 = nil
      bench.accelSlipSum = 0
      bench.accelSamples = 0
    elseif bench.accelState == "armed" and (spdKmh >= 1.0 or thr > 0.3) then
      bench.accelState = "running"
      bench.accelTime = 0
    elseif bench.accelState == "running" then
      bench.accelTime = bench.accelTime + dt
      local wSpd = (electrics.values.wheelspeed or 0) * 3.6
      if spdKmh > 5 then
        bench.accelSlipSum = bench.accelSlipSum + math.max(0, wSpd - spdKmh) / math.max(10, spdKmh)
        bench.accelSamples = bench.accelSamples + 1
      end
      if not bench.t60 and spdKmh >= 60 then
        bench.t60 = bench.accelTime
        log("I", "bmwi3_debug", string.format("BENCH_0_60  time=%.2fs (real ~3.7s)", bench.t60))
      end
      if spdKmh >= 100 then
        local avgSlip = bench.accelSamples > 0 and (bench.accelSlipSum / bench.accelSamples * 100) or 0
        log("I", "bmwi3_debug", string.format(
          "BENCH_0_100 time=%.2fs (real 7.3s) | 0-60=%.2fs | avgWheelspin=%.0f%% | peakPwr=%.1fkW",
          bench.accelTime, bench.t60 or 0, avgSlip, bench.peakDriveKw))
        bench.accelState = "done"
      elseif bench.accelTime > 20 or brk > 0.2 then
        bench.accelState = "idle"
      end
    end

    -- 100-0 km/h braking benchmark
    if not bench.brakeActive and spdKmh >= 95 and brk > 0.5 then
      bench.brakeActive = true
      bench.brakeStartPos = vec3(pos.x, pos.y, pos.z)
      bench.brakeStartSpeed = spdKmh
      bench.brakePeakG = 0
    elseif bench.brakeActive then
      local decelG = math.abs((sensors.gy or 0) / 9.81)
      if decelG > bench.brakePeakG then bench.brakePeakG = decelG end
      if spdKmh < 1.0 then
        local stopM = vec3(pos.x - bench.brakeStartPos.x, pos.y - bench.brakeStartPos.y, 0):length()
        -- Scale linearly by (100 / v0)^2 so a 97 km/h start normalizes cleanly to 100-0 m
        local norm100 = stopM * (100 / bench.brakeStartSpeed) ^ 2
        log("I", "bmwi3_debug", string.format(
          "BENCH_BRAKE from=%.1fkm/h dist=%.1fm (norm100=%.1fm, real ~36.5m) | peakDecel=%.2fg",
          bench.brakeStartSpeed, stopM, norm100, bench.brakePeakG))
        bench.brakeActive = false
      elseif brk < 0.2 then
        bench.brakeActive = false
      end
    end

    -- Quiet suspension health guard
    local flSteer, flCamb = wheelAngles("fw1l", "fw1ll", true)
    local frSteer, frCamb = wheelAngles("fw1r", "fw1rr", false)
    local rlToe, rlCamb = wheelAngles("rw1l", "rw1ll", true)
    local rrToe, rrCamb = wheelAngles("rw1r", "rw1rr", false)
    bench.maxFrontSteer = math.max(bench.maxFrontSteer, math.abs(flSteer), math.abs(frSteer))
    bench.maxRearToe = math.max(bench.maxRearToe, math.abs(rlToe), math.abs(rrToe))
    bench.maxRearCamb = math.max(bench.maxRearCamb, math.abs(rlCamb), math.abs(rrCamb))

    anomTimer = anomTimer + dt
    if anomTimer >= 0.5 then
      if math.abs(flSteer) > 46 or math.abs(frSteer) > 46 or math.abs(flCamb) > 16 or math.abs(frCamb) > 16 then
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

    -- Low-speed FFB rattle diagnostic (0..25 km/h, 0.6s windows)
    if spdKmh < 25 then
      local n = ffbBuf.n + 1
      ffbBuf.n = n
      ffbBuf.t = ffbBuf.t + dt
      ffbBuf.spdSum = ffbBuf.spdSum + spdKmh
      ffbBuf.strSum = ffbBuf.strSum + (electrics.values.steering_input or 0)
      ffbBuf.ffb[n] = (hydros and hydros.forceAtWheelNorm or 0) * 100
      ffbBuf.dL[n] = beamLenMm("fksl", "frkl")
      ffbBuf.dR[n] = beamLenMm("fksr", "frkr")
      ffbBuf.flS[n] = flSteer
      ffbBuf.frS[n] = frSteer
      if ffbBuf.t >= 0.6 and n >= 10 then
        local avgSpd = ffbBuf.spdSum / n
        local avgStr = ffbBuf.strSum / n
        local ffbP2P, ffbRms, ffbZc = stats1d(ffbBuf.ffb)
        local dLP2P, _, _ = stats1d(ffbBuf.dL)
        local dRP2P, _, _ = stats1d(ffbBuf.dR)
        local flSP2P, _, _ = stats1d(ffbBuf.flS)
        local frSP2P, _, _ = stats1d(ffbBuf.frS)
        local ffbHz = ffbZc / (2 * ffbBuf.t)
        local ray16Hz = 16 * ((avgSpd / 3.6) / (2 * math.pi * 0.3498))
        if ffbP2P > 2.0 then
          log("I", "bmwi3_debug", string.format(
            "FFB_DIAG spd=%.1fkm/h str=%.2f | ffbP2P=%.1f%% rms=%.1f%% ffbHz=%.1fHz (16ray=%.1fHz) | hydroP2P=(L:%.2fmm R:%.2fmm) steerP2P=(L:%.2fdeg R:%.2fdeg)",
            avgSpd, avgStr, ffbP2P, ffbRms, ffbHz, ray16Hz, dLP2P, dRP2P, flSP2P, frSP2P))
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
M.reset = function() pcall(initData) end
M.updateGFX = updateGFX
M.onBeamBroke = onBeamBroke
M.onBeamDeformed = onBeamDeformed
M.summary = function() pcall(logSummary, "SUMMARY") end
M.resetBench = function() pcall(resetBench); log("I", "bmwi3_debug", "benchmarks reset") end

return M
